"""Coleta, de forma conservadora, transcrições públicas do Catálogo da RNP.

O coletor visita somente páginas do domínio ``catalogodefraudes.rnp.br``. Ele não
baixa imagens, não segue endereços contidos nas mensagens e não executa conteúdo.
Por padrão, seleciona as 300 transcrições textuais mais recentes sem duplicatas
exatas e registra também uma trilha de auditoria dos itens inspecionados.

Exemplo:
    python scripts/collect_rnp_catalog.py --target 300
"""

from __future__ import annotations

from typing import Any, TextIO

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import argparse
import csv
import hashlib
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from logging import Logger
from pathlib import Path

from tcc_phishing.logging_utils import (
    get_logger,
    run_logged_script,
    warn_before_overwrite,
)

LOGGER: Logger = get_logger("scripts.collect_rnp_catalog")


BASE_URL: str = "https://catalogodefraudes.rnp.br"
USER_AGENT: str = (
    "UERJ-TCC-phishing-research/0.2 (contato acadêmico; coleta pública conservadora)"
)
LISTING_LINK: re.Pattern[str] = re.compile(r'href=["\']/frauds/(\d+)["\']')
ALL_HASHES: re.Pattern[str] = re.compile(r"(?m)^#{20,}\s*$")
FORMULA_PREFIXES: tuple[str, str, str, str] = ("=", "+", "-", "@")

OUTPUT_FIELDS: list[str] = [
    "record_id",
    "id_rnp",
    "data_inclusao",
    "titulo",
    "assunto",
    "descricao",
    "texto",
    "tags",
    "url_fonte",
    "fonte",
    "classe",
    "label",
    "ordem_coleta",
    "tamanho_texto",
    "hash_texto",
    "status_inclusao",
    "duplicata_exata_de",
    "coletado_em_utc",
    "persuasao_urgencia",
    "persuasao_medo",
    "persuasao_autoridade",
    "persuasao_beneficio",
    "acao_clicar",
    "acao_abrir_anexo",
    "acao_responder",
    "acao_pagar",
    "acao_fornecer_dados",
    "revisado_manual",
    "observacoes",
]


def fetch(url: str, retries: int = 4) -> str:
    """Obtém uma página pública com repetição limitada e espera progressiva."""

    if urllib.parse.urlparse(url).netloc != "catalogodefraudes.rnp.br":
        raise ValueError(f"Domínio não autorizado: {url}")

    request: urllib.request.Request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT}
    )
    attempt: int
    for attempt in range(retries):
        try:
            response: Any
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError):
            if attempt + 1 == retries:
                raise

            time.sleep(2**attempt)

    raise RuntimeError("Falha inesperada na coleta")


def plain(fragment: str) -> str:
    """Converte um pequeno fragmento HTML em texto normalizado."""

    without_tags: str = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(without_tags)).strip()


def first_group(pattern: str, page: str) -> str:
    match: re.Match[str] | None = re.search(
        pattern, page, flags=re.IGNORECASE | re.DOTALL
    )
    if match:
        selected_value_1: str = plain(match.group(1))
    else:
        selected_value_1 = ""

    return selected_value_1


def remove_rnp_notice(content: str) -> str:
    """Remove o aviso padronizado que antecede algumas transcrições."""

    matches: list[re.Match[str]] = list(ALL_HASHES.finditer(content))
    if len(matches) >= 2 and content[: matches[1].end()].count("\n") <= 35:
        content = content[matches[1].end() :]

    return content.strip()


def normalize_for_hash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def safe_for_spreadsheet(value: object) -> object:
    """Evita que texto importado seja interpretado como fórmula em planilhas."""

    if not isinstance(value, str):
        return value

    stripped: str = value.lstrip()
    if stripped.startswith(FORMULA_PREFIXES):
        return "'" + value

    return value


def parse_detail(
    fraud_id: str, page: str, order: int, collected_at: str
) -> dict[str, object]:
    title: str = first_group(r"<h2>(.*?)</h2>", page)
    subject: str = first_group(r"<h4>\s*Assunto da mensagem:\s*(.*?)</h4>", page)
    date_text: str = first_group(r"<h4>\s*Data de inclusão:\s*(.*?)</h4>", page)

    description: str = ""
    date_match: re.Match[str] | None = re.search(
        r"<h4>\s*Data de inclusão:.*?</h4>(.*?)(?:<h4>|<h2>)",
        page,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if date_match:
        description = first_group(r"<p>(.*?)</p>", date_match.group(1))

    content_match: re.Match[str] | None = re.search(
        r"<h4>\s*Conteúdo da mensagem\s*</h4>\s*<pre>(.*?)</pre>",
        page,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if content_match:
        content: str = remove_rnp_notice(html.unescape(content_match.group(1)).strip())
    else:
        content = ""

    content = content.replace("\r\n", "\n").replace("\r", "\n")

    tags: list[str] = _detail_tags(page)

    if content:
        digest: str = hashlib.sha256(
            normalize_for_hash(content).encode("utf-8")
        ).hexdigest()
    else:
        digest = ""

    nonempty_tags: list[str] = []
    tag: str
    for tag in tags:
        if tag:
            nonempty_tags.append(tag)

    return {
        "record_id": f"rnp-{fraud_id}",
        "id_rnp": fraud_id,
        "data_inclusao": date_text,
        "titulo": title,
        "assunto": subject,
        "descricao": description,
        "texto": content,
        "tags": "|".join(nonempty_tags),
        "url_fonte": f"{BASE_URL}/frauds/{fraud_id}",
        "fonte": "rnp_catalogo",
        "classe": "phishing",
        "label": 1,
        "ordem_coleta": order,
        "tamanho_texto": len(content),
        "hash_texto": digest,
        "status_inclusao": "pendente",
        "duplicata_exata_de": "",
        "coletado_em_utc": collected_at,
        "persuasao_urgencia": "",
        "persuasao_medo": "",
        "persuasao_autoridade": "",
        "persuasao_beneficio": "",
        "acao_clicar": "",
        "acao_abrir_anexo": "",
        "acao_responder": "",
        "acao_pagar": "",
        "acao_fornecer_dados": "",
        "revisado_manual": "",
        "observacoes": "",
    }


def _detail_tags(page: str) -> list[str]:
    """Localiza o bloco HTML antes de extrair e limpar cada rótulo público."""
    tags: list[str] = []
    match: re.Match[str] | None = re.search(
        r"<ul\s+class=[\"']tag-cloud[\"']>(.*?)</ul>",
        page,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if match is None or not plain(match.group(1)):
        return tags

    item: str
    for item in re.findall(
        r"<li[^>]*>(.*?)</li>", match.group(1), flags=re.IGNORECASE | re.DOTALL
    ):
        tags.append(plain(item))

    return tags


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    warn_before_overwrite(path, LOGGER)
    handle: TextIO
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer: csv.DictWriter[str] = csv.DictWriter(
            handle, fieldnames=OUTPUT_FIELDS, extrasaction="ignore"
        )
        writer.writeheader()
        row: dict[str, object]
        for row in rows:
            safe_fields: dict[str, object] = {}
            key: str
            for key in OUTPUT_FIELDS:
                safe_fields[key] = safe_for_spreadsheet(row.get(key, ""))

            writer.writerow(safe_fields)


def collect(
    target: int, output_dir: Path, delay: float, max_pages: int
) -> dict[str, object]:
    selected: list[dict[str, object]] = []
    audit: list[dict[str, object]] = []
    seen_ids: set[str] = set()
    seen_hashes: dict[str, str] = {}
    collected_at: str = datetime.now(timezone.utc).isoformat(timespec="seconds")

    page_number: int
    for page_number in range(1, max_pages + 1):
        if page_number == 1:
            listing_suffix: str = "/"
        else:
            listing_suffix = f"/?page={page_number}"

        listing_url: str = BASE_URL + (listing_suffix)
        listing: str = fetch(listing_url)
        page_ids: list[Any] = []
        fraud_id: str
        for fraud_id in LISTING_LINK.findall(listing):
            if fraud_id not in seen_ids:
                page_ids.append(fraud_id)
                seen_ids.add(fraud_id)

        if not page_ids:
            break

        for fraud_id in page_ids:
            detail_url: str = f"{BASE_URL}/frauds/{fraud_id}"
            error: BaseException
            try:
                detail: str = fetch(detail_url)
                row: dict[str, object] = parse_detail(
                    fraud_id, detail, len(audit) + 1, collected_at
                )
                digest: str = str(row["hash_texto"])
                if not str(row["texto"]).strip():
                    row["status_inclusao"] = "excluido_sem_texto"
                elif digest in seen_hashes:
                    row["status_inclusao"] = "excluido_duplicata_exata"
                    row["duplicata_exata_de"] = seen_hashes[digest]
                else:
                    row["status_inclusao"] = "incluido"
                    seen_hashes[digest] = str(row["record_id"])
                    selected.append(row)

                audit.append(row)
            except (
                Exception
            ) as error:  # mantém trilha de falhas sem perder toda a coleta
                LOGGER.warning(
                    "Falha na coleta de um registro (%s).", type(error).__name__
                )
                empty_audit_fields: dict[str, str] = {}
                field: str
                for field in OUTPUT_FIELDS:
                    empty_audit_fields[field] = ""

                audit.append(
                    {
                        **empty_audit_fields,
                        "record_id": f"rnp-{fraud_id}",
                        "id_rnp": fraud_id,
                        "url_fonte": detail_url,
                        "fonte": "rnp_catalogo",
                        "classe": "phishing",
                        "label": 1,
                        "ordem_coleta": len(audit) + 1,
                        "status_inclusao": "erro_coleta",
                        "coletado_em_utc": collected_at,
                        "observacoes": f"{type(error).__name__}: {error}",
                    }
                )

            if len(audit) % 10 == 0 or len(selected) >= target:
                LOGGER.info(
                    "Página=%s inspecionados=%s incluídos=%s/%s.",
                    page_number,
                    len(audit),
                    len(selected),
                    target,
                )

            if len(selected) >= target:
                break

            time.sleep(delay)

        if len(selected) >= target:
            break

    selected = selected[:target]
    return _write_collection_results(selected, audit, output_dir, collected_at, target)


def _write_collection_results(
    selected: list[dict[str, object]],
    audit: list[dict[str, object]],
    output_dir: Path,
    collected_at: str,
    target: int,
) -> dict[str, object]:
    """Persiste seleção e auditoria sem misturar a escrita com a navegação."""
    dataset_path: Path = output_dir / "rnp.csv"
    audit_path: Path = output_dir / "rnp_catalogo_auditoria.csv"
    metadata_path: Path = output_dir / "rnp_catalogo_metadata.json"
    write_csv(dataset_path, selected)
    write_csv(audit_path, audit)

    status_counts: dict[str, int] = {}
    row: dict[str, object]
    for row in audit:
        status: str = str(row["status_inclusao"])
        status_counts[status] = status_counts.get(status, 0) + 1

    metadata: dict[str, object] = {
        "fonte": BASE_URL,
        "data_coleta_utc": collected_at,
        "criterio": "itens mais recentes com transcrição textual e sem duplicatas exatas",
        "meta_registros": target,
        "registros_incluidos": len(selected),
        "registros_inspecionados": len(audit),
        "status": status_counts,
        "arquivo_dados": str(dataset_path),
        "arquivo_auditoria": str(audit_path),
        "observacao": "Imagens não foram baixadas; duplicatas por campanha ainda exigem auditoria.",
    }
    warn_before_overwrite(metadata_path, LOGGER)
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return metadata


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=int, default=300)
    parser.add_argument("--output", type=Path, default=Path("data/raw/rnp"))
    parser.add_argument("--delay", type=float, default=0.35)
    parser.add_argument("--max-pages", type=int, default=100)
    args: argparse.Namespace = parser.parse_args()
    if args.target <= 0 or args.delay < 0 or args.max_pages <= 0:
        raise SystemExit(
            "target e max-pages devem ser positivos; delay não pode ser negativo"
        )

    result: dict[str, object] = collect(
        args.target, args.output, args.delay, args.max_pages
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    run_logged_script(main, LOGGER)
