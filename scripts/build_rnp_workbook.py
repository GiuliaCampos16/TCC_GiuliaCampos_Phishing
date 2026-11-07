"""Gera uma planilha XLSX auditável a partir da coleta textual da RNP."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING, TextIO, cast

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


if TYPE_CHECKING:
    import openpyxl.cell.cell
    import openpyxl.styles.fills
    import openpyxl.styles.fonts
    import openpyxl.workbook.workbook
    import openpyxl.worksheet.table

import argparse
import csv
import json
from datetime import datetime
from logging import Logger
from pathlib import Path

from openpyxl import Workbook
from openpyxl.cell.cell import Cell, MergedCell
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

from tcc_phishing.logging_utils import (
    get_logger,
    run_logged_script,
    warn_before_overwrite,
)

LOGGER: Logger = get_logger("scripts.build_rnp_workbook")


HEADER_FILL: openpyxl.styles.fills.PatternFill = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT: openpyxl.styles.fonts.Font = Font(color="FFFFFF", bold=True)

FIELD_DESCRIPTIONS: dict[str, str] = {
    "record_id": "Identificador interno estável, formado pelo prefixo rnp e o ID público.",
    "id_rnp": "Identificador numérico da entrada no Catálogo de Fraudes da RNP.",
    "data_inclusao": "Data de inclusão informada pelo catálogo, no formato dia/mês/ano.",
    "titulo": "Título atribuído pela RNP à fraude.",
    "assunto": "Assunto da mensagem fraudulenta transcrita pela RNP.",
    "descricao": "Descrição educativa publicada pela RNP.",
    "texto": "Transcrição textual da mensagem; aviso padronizado da RNP removido.",
    "tags": "Tags públicas da RNP, separadas por barra vertical.",
    "url_fonte": "Página pública específica do registro no catálogo.",
    "fonte": "Nome padronizado da fonte.",
    "classe": "Classe textual do registro.",
    "label": "Rótulo numérico: 1 representa phishing.",
    "ordem_coleta": "Posição em que o registro foi encontrado, do mais recente ao mais antigo.",
    "tamanho_texto": "Quantidade de caracteres da transcrição.",
    "hash_texto": "SHA-256 do texto normalizado, usado para duplicatas exatas.",
    "status_inclusao": "Indica inclusão ou motivo de exclusão.",
    "duplicata_exata_de": "Record ID da primeira cópia quando o texto é duplicado.",
    "coletado_em_utc": "Data e hora da coleta em UTC.",
    "persuasao_urgencia": "Campo de anotação manual: 1, 0 ou vazio.",
    "persuasao_medo": "Campo de anotação manual: 1, 0 ou vazio.",
    "persuasao_autoridade": "Campo de anotação manual: 1, 0 ou vazio.",
    "persuasao_beneficio": "Campo de anotação manual: 1, 0 ou vazio.",
    "acao_clicar": "Campo de anotação manual: 1, 0 ou vazio.",
    "acao_abrir_anexo": "Campo de anotação manual: 1, 0 ou vazio.",
    "acao_responder": "Campo de anotação manual: 1, 0 ou vazio.",
    "acao_pagar": "Campo de anotação manual: 1, 0 ou vazio.",
    "acao_fornecer_dados": "Campo de anotação manual: 1, 0 ou vazio.",
    "revisado_manual": "Preencher com 1 depois da conferência humana.",
    "observacoes": "Anotações livres da revisão.",
}


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    handle: TextIO
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader: csv.DictReader[str] = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def safe_cell(value: str) -> str:
    if value.lstrip().startswith(("=", "+", "-", "@")):
        selected_value_1: str = "'" + value
    else:
        selected_value_1 = value

    return selected_value_1


def style_header(sheet: Worksheet) -> None:
    cell: Cell | MergedCell
    for cell in sheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")


def add_data_sheet(workbook: Workbook, name: str, path: Path) -> None:
    rows: list[dict[str, str]]
    fields: list[str]
    fields, rows = read_csv(path)
    sheet: Worksheet = workbook.create_sheet(name)
    sheet.append(fields)
    row: dict[str, str]
    for row in rows:
        safe_cells: list[str] = []
        field: str
        for field in fields:
            safe_cells.append(safe_cell(row.get(field, "")))

        sheet.append(safe_cells)

    style_header(sheet)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    sheet.sheet_view.showGridLines = False
    sheet.row_dimensions[1].height = 30

    compact: set[str] = {
        "record_id",
        "id_rnp",
        "data_inclusao",
        "fonte",
        "classe",
        "label",
        "ordem_coleta",
        "tamanho_texto",
        "status_inclusao",
        "revisado_manual",
    }
    wide: set[str] = {
        "titulo",
        "assunto",
        "tags",
        "url_fonte",
        "duplicata_exata_de",
        "observacoes",
    }
    very_wide: set[str] = {"descricao", "texto"}
    index: int
    for index, field in enumerate(fields, start=1):
        letter: str = cast(Cell, sheet.cell(1, index)).column_letter
        if field in compact:
            sheet.column_dimensions[letter].width = 18
        else:
            if field in wide:
                sheet.column_dimensions[letter].width = 34
            else:
                if field in very_wide:
                    sheet.column_dimensions[letter].width = 65
                else:
                    sheet.column_dimensions[letter].width = 22

    sheet_row: tuple[Cell | MergedCell, ...]
    cell: Cell | MergedCell
    for sheet_row in sheet.iter_rows(min_row=2):
        for cell in sheet_row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    if rows:
        table: Table = Table(displayName=f"Tabela{name.title()}", ref=sheet.dimensions)
        table.tableStyleInfo = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        sheet.add_table(table)

    if "url_fonte" in fields:
        column: int = fields.index("url_fonte") + 1
        row_number: int
        for row_number in range(2, sheet.max_row + 1):
            cell = sheet.cell(row_number, column)
            if cell.value:
                cell.hyperlink = cast(str, cell.value)
                cell.style = "Hyperlink"


def build(dataset: Path, audit: Path, metadata: Path, output: Path) -> None:
    details: dict[str, Any] = json.loads(metadata.read_text(encoding="utf-8"))
    dataset_rows: list[dict[str, str]]
    _: Any
    _, dataset_rows = read_csv(dataset)
    dates: list[datetime] = []
    dataset_row: dict[str, str]
    for dataset_row in dataset_rows:
        if dataset_row.get("data_inclusao"):
            dates.append(datetime.strptime(dataset_row["data_inclusao"], "%d/%m/%y"))

    if dates:
        period: str = f"{min(dates):%d/%m/%Y} a {max(dates):%d/%m/%Y}"
    else:
        period = "não disponível"

    workbook: openpyxl.workbook.workbook.Workbook = Workbook()
    summary: Worksheet = cast(Worksheet, workbook.active)
    summary.title = "resumo"
    summary.append(["Campo", "Valor"])
    summary_rows: list[tuple[str, Any]] = [
        ("Fonte", details["fonte"]),
        ("Data da coleta (UTC)", details["data_coleta_utc"]),
        ("Critério", details["criterio"]),
        ("Registros incluídos", details["registros_incluidos"]),
        ("Registros inspecionados", details["registros_inspecionados"]),
        (
            "Duplicatas exatas excluídas",
            details["status"].get("excluido_duplicata_exata", 0),
        ),
        ("Período", period),
        ("Papel no TCC", "Conjunto externo textual; reportar principalmente recall."),
        (
            "Aviso",
            "Imagens não foram baixadas. Campanhas semelhantes ainda precisam de revisão.",
        ),
    ]
    summary_row: tuple[str, Any]
    for summary_row in summary_rows:
        summary.append(summary_row)

    style_header(summary)
    summary.column_dimensions["A"].width = 32
    summary.column_dimensions["B"].width = 95
    sheet_row: tuple[Cell | MergedCell, ...]
    cell: Cell | MergedCell
    for sheet_row in summary.iter_rows(min_row=2):
        for cell in sheet_row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    add_data_sheet(workbook, "mensagens", dataset)
    add_data_sheet(workbook, "auditoria", audit)

    dictionary: Worksheet = workbook.create_sheet("dicionario")
    dictionary.append(["Campo", "Descrição"])
    description: str
    field: str
    for field, description in FIELD_DESCRIPTIONS.items():
        dictionary.append([field, description])

    style_header(dictionary)
    dictionary.freeze_panes = "A2"
    dictionary.column_dimensions["A"].width = 31
    dictionary.column_dimensions["B"].width = 100
    for sheet_row in dictionary.iter_rows(min_row=2):
        sheet_row[1].alignment = Alignment(wrap_text=True, vertical="top")

    output.parent.mkdir(parents=True, exist_ok=True)
    warn_before_overwrite(output, LOGGER)
    workbook.save(output)
    LOGGER.info("Planilha RNP salva: %s mensagens; quatro abas.", len(dataset_rows))


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("data/raw/rnp/rnp.csv"))
    parser.add_argument(
        "--audit", type=Path, default=Path("data/raw/rnp/rnp_catalogo_auditoria.csv")
    )
    parser.add_argument(
        "--metadata", type=Path, default=Path("data/raw/rnp/rnp_catalogo_metadata.json")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("data/raw/rnp/rnp_catalogo_300.xlsx")
    )
    args: argparse.Namespace = parser.parse_args()
    build(args.dataset, args.audit, args.metadata, args.output)
    print(args.output)


if __name__ == "__main__":
    run_logged_script(main, LOGGER)
