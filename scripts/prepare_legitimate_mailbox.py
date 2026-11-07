"""Prepara e-mails legítimos privados exportados em MBOX para revisão humana.

Fluxo seguro em duas etapas:

1. ``scan`` lê um ou mais arquivos MBOX, extrai somente assunto e texto,
   anonimiza identificadores comuns e cria uma planilha de candidatos.
2. A pesquisadora revisa a planilha e preenche ``incluir=1`` e
   ``revisado_privacidade=1`` em exatamente 300 linhas.
3. ``finalize`` valida a revisão e produz ``legitimos.csv`` para o pipeline.

Anexos não são extraídos e URLs não são acessadas.
"""

from __future__ import annotations

from typing import Any, TYPE_CHECKING, TextIO

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


if TYPE_CHECKING:
    import tcc_phishing.email_parser

import argparse
import csv
import hashlib
import re
from datetime import datetime
from logging import Logger
from pathlib import Path

from tcc_phishing.anonymize import anonymize_text, normalize_for_deduplication
from tcc_phishing.email_parser import iter_mbox
from tcc_phishing.prepare import language_score

from tcc_phishing.logging_utils import (
    get_logger,
    run_logged_script,
    warn_before_overwrite,
)

LOGGER: Logger = get_logger("scripts.prepare_legitimate_mailbox")


CANDIDATE_FIELDS: list[str] = [
    "record_id",
    "data",
    "assunto",
    "texto",
    "arquivo_origem",
    "ordem_origem",
    "tamanho_texto",
    "hash_texto",
    "idioma",
    "confianca_idioma",
    "status_preparo",
    "duplicata_exata_de",
    "categoria",
    "incluir",
    "revisado_privacidade",
    "observacoes",
]

FINAL_FIELDS: list[str] = [
    "record_id",
    "data",
    "assunto",
    "texto",
    "categoria",
    "fonte",
    "classe",
    "label",
]

REPLY_MARKERS: list[re.Pattern[str]] = [
    re.compile(r"^Em .+ escreveu:\s*$", re.IGNORECASE),
    re.compile(
        r"^-{2,}\s*(?:Original Message|Mensagem original|Forwarded message).*$",
        re.IGNORECASE,
    ),
    re.compile(r"^From:\s.+$", re.IGNORECASE),
]


def strip_quoted_history(text: str) -> str:
    """Remove citações evidentes de respostas sem tentar interpretar o conteúdo."""

    kept: list[str] = []
    line: str
    for line in (text or "").splitlines():
        stripped: str = line.strip()
        if stripped.startswith(">"):
            continue

        matches_reply_marker: bool = False
        pattern: re.Pattern[str]
        for pattern in REPLY_MARKERS:
            if pattern.match(stripped):
                matches_reply_marker = True
                break

        if matches_reply_marker:
            break

        kept.append(line)

    return "\n".join(kept).strip()


def date_score(value: str) -> float:
    try:
        parsed: datetime = datetime.fromisoformat(value)
        return parsed.timestamp()
    except (TypeError, ValueError, OSError):
        return 0.0


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    warn_before_overwrite(path, LOGGER)
    handle: TextIO
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer: csv.DictWriter[str] = csv.DictWriter(
            handle, fieldnames=fields, extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(rows)


def _candidate_date(row: dict[str, object]) -> float:
    """Prioriza os candidatos mais recentes para a revisão."""
    return date_score(str(row["data"]))


def _review_order(row: dict[str, object]) -> tuple[bool, float]:
    """Candidatos aparecem primeiro, em ordem decrescente de data."""
    return row["status_preparo"] != "candidato", -date_score(str(row["data"]))


def scan(paths: list[Path], output: Path, reserve: int, minimum_length: int) -> None:
    rows: list[dict[str, object]] = _read_mailbox_rows(paths, minimum_length)
    candidates: list[dict[str, object]] = []
    row: dict[str, object]
    for row in rows:
        if row["status_preparo"] == "candidato":
            candidates.append(row)

    candidates.sort(key=_candidate_date, reverse=True)
    allowed_ids: set[object] = set()
    for row in candidates[:reserve]:
        allowed_ids.add(row["record_id"])

    for row in rows:
        if row["status_preparo"] == "candidato" and row["record_id"] not in allowed_ids:
            row["status_preparo"] = "reserva_excedente"

    rows.sort(key=_review_order)
    write_csv(output, CANDIDATE_FIELDS, rows)
    print(f"Arquivo: {output}")
    LOGGER.info(
        "Scan concluído: %s mensagens lidas; %s candidatas para revisão.",
        len(rows),
        min(len(candidates), reserve),
    )
    print(f"Mensagens lidas: {len(rows)}")
    print(f"Candidatos para revisão: {min(len(candidates), reserve)}")


def _read_mailbox_rows(
    paths: list[Path], minimum_length: int
) -> list[dict[str, object]]:
    """Lê e classifica candidatos antes da seleção e da ordenação para revisão."""
    rows: list[dict[str, object]] = []
    seen_hashes: dict[str, str] = {}
    path: Path
    for path in paths:
        if not path.exists():
            raise FileNotFoundError(path)

        message: tcc_phishing.email_parser.ParsedEmail
        index: int
        for index, message in enumerate(iter_mbox(path)):
            subject: str = anonymize_text(message.subject, message.known_names)
            body: str = anonymize_text(
                strip_quoted_history(message.body_text), message.known_names
            )
            combined: str = f"{subject}\n{body}".strip()
            normalized: str = normalize_for_deduplication(combined)
            if normalized:
                digest: str = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
            else:
                digest = ""

            record_id: str = f"legitimo-{message.message_id_hash[:20]}"
            confidence: float
            language: str
            language, confidence = language_score(combined, "pt")
            status: str = "candidato"
            duplicate_of: str = ""
            if len(combined) < minimum_length:
                status = "excluido_curto"
            elif language != "pt" or confidence < 0.80:
                status = "excluido_idioma"
            elif digest in seen_hashes:
                status = "excluido_duplicata_exata"
                duplicate_of = seen_hashes[digest]
            else:
                seen_hashes[digest] = record_id

            rows.append(
                {
                    "record_id": record_id,
                    "data": message.date,
                    "assunto": subject,
                    "texto": body,
                    "arquivo_origem": path.name,
                    "ordem_origem": index,
                    "tamanho_texto": len(combined),
                    "hash_texto": digest,
                    "idioma": language,
                    "confianca_idioma": round(confidence, 6),
                    "status_preparo": status,
                    "duplicata_exata_de": duplicate_of,
                    "categoria": "",
                    "incluir": "",
                    "revisado_privacidade": "",
                    "observacoes": "",
                }
            )

    return rows


def finalize(input_path: Path, output: Path, target: int) -> None:
    handle: TextIO
    with input_path.open(encoding="utf-8-sig", newline="") as handle:
        rows: list[dict[str | Any, str | Any]] = list(csv.DictReader(handle))

    approved: list[dict[str | Any, str | Any]] = []
    row: dict[str | Any, str | Any]
    for row in rows:
        if (
            row.get("incluir", "").strip() == "1"
            and row.get("revisado_privacidade", "").strip() == "1"
            and (row.get("status_preparo") == "candidato")
        ):
            approved.append(row)

    if len(approved) != target:
        raise SystemExit(
            f"A planilha possui {len(approved)} mensagens aprovadas; são necessárias exatamente {target}."
        )

    hashes: list[str | Any] = []
    for row in approved:
        hashes.append(row["hash_texto"])

    if len(hashes) != len(set(hashes)):
        raise SystemExit("Há duplicatas exatas entre as mensagens aprovadas.")

    final_rows: list[dict[str, int | str | Any]] = []
    for row in approved:
        final_rows.append(
            {
                "record_id": row["record_id"],
                "data": row["data"],
                "assunto": row["assunto"],
                "texto": row["texto"],
                "categoria": row["categoria"],
                "fonte": "legitimos_privados",
                "classe": "legitimo",
                "label": 0,
            }
        )

    write_csv(output, FINAL_FIELDS, final_rows)
    LOGGER.info("Base legítima finalizada: %s mensagens.", len(final_rows))
    print(f"Base final: {output} ({len(final_rows)} mensagens)")


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser] = (
        parser.add_subparsers(dest="command", required=True)
    )

    scan_parser: argparse.ArgumentParser = subparsers.add_parser(
        "scan", help="Gera candidatos anonimizados para revisão."
    )
    scan_parser.add_argument("--input", type=Path, nargs="+", required=True)
    scan_parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/private/legitimos/legitimos_candidatos.csv"),
    )
    scan_parser.add_argument("--reserve", type=int, default=400)
    scan_parser.add_argument("--minimum-length", type=int, default=50)

    final_parser: argparse.ArgumentParser = subparsers.add_parser(
        "finalize", help="Valida a revisão e gera os 300 legítimos."
    )
    final_parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/private/legitimos/legitimos_candidatos.csv"),
    )
    final_parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/private/legitimos/legitimos.csv"),
    )
    final_parser.add_argument("--target", type=int, default=300)

    args: argparse.Namespace = parser.parse_args()
    if args.command == "scan":
        scan(args.input, args.output, args.reserve, args.minimum_length)
    else:
        finalize(args.input, args.output, args.target)


if __name__ == "__main__":
    run_logged_script(main, LOGGER)
