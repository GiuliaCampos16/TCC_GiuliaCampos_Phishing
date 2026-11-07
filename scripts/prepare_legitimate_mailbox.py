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

from tcc_phishing.logging_utils import get_logger, setup_logging


LOGGER: Logger = get_logger("scripts.prepare_legitimate_mailbox")


CANDIDATE_FIELDS = [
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

FINAL_FIELDS = [
    "record_id",
    "data",
    "assunto",
    "texto",
    "categoria",
    "fonte",
    "classe",
    "label",
]

REPLY_MARKERS = [
    re.compile(r"^Em .+ escreveu:\s*$", re.IGNORECASE),
    re.compile(r"^-{2,}\s*(?:Original Message|Mensagem original|Forwarded message).*$", re.IGNORECASE),
    re.compile(r"^From:\s.+$", re.IGNORECASE),
]


def strip_quoted_history(text: str) -> str:
    """Remove citações evidentes de respostas sem tentar interpretar o conteúdo."""

    kept: list[str] = []
    for line in (text or "").splitlines():
        stripped = line.strip()
        if stripped.startswith(">"):
            continue
        if any(pattern.match(stripped) for pattern in REPLY_MARKERS):
            break
        kept.append(line)
    return "\n".join(kept).strip()


def date_score(value: str) -> float:
    try:
        parsed = datetime.fromisoformat(value)
        return parsed.timestamp()
    except (TypeError, ValueError, OSError):
        return 0.0


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def scan(paths: list[Path], output: Path, reserve: int, minimum_length: int) -> None:
    rows: list[dict[str, object]] = []
    seen_hashes: dict[str, str] = {}
    for path in paths:
        if not path.exists():
            raise FileNotFoundError(path)
        for index, message in enumerate(iter_mbox(path)):
            subject = anonymize_text(message.subject, message.known_names)
            body = anonymize_text(strip_quoted_history(message.body_text), message.known_names)
            combined = f"{subject}\n{body}".strip()
            normalized = normalize_for_deduplication(combined)
            digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest() if normalized else ""
            record_id = f"legitimo-{message.message_id_hash[:20]}"
            language, confidence = language_score(combined, "pt")
            status = "candidato"
            duplicate_of = ""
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

    candidates = [row for row in rows if row["status_preparo"] == "candidato"]
    candidates.sort(key=lambda row: date_score(str(row["data"])), reverse=True)
    allowed_ids = {row["record_id"] for row in candidates[:reserve]}
    for row in rows:
        if row["status_preparo"] == "candidato" and row["record_id"] not in allowed_ids:
            row["status_preparo"] = "reserva_excedente"
    rows.sort(
        key=lambda row: (
            row["status_preparo"] != "candidato",
            -date_score(str(row["data"])),
        )
    )
    write_csv(output, CANDIDATE_FIELDS, rows)
    print(f"Arquivo: {output}")
    LOGGER.info("Scan concluído: %s mensagens lidas; %s candidatas para revisão.", len(rows), min(len(candidates), reserve))
    print(f"Mensagens lidas: {len(rows)}")
    print(f"Candidatos para revisão: {min(len(candidates), reserve)}")


def finalize(input_path: Path, output: Path, target: int) -> None:
    with input_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    approved = [
        row
        for row in rows
        if row.get("incluir", "").strip() == "1"
        and row.get("revisado_privacidade", "").strip() == "1"
        and row.get("status_preparo") == "candidato"
    ]
    if len(approved) != target:
        raise SystemExit(
            f"A planilha possui {len(approved)} mensagens aprovadas; são necessárias exatamente {target}."
        )
    hashes = [row["hash_texto"] for row in approved]
    if len(hashes) != len(set(hashes)):
        raise SystemExit("Há duplicatas exatas entre as mensagens aprovadas.")
    final_rows = [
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
        for row in approved
    ]
    write_csv(output, FINAL_FIELDS, final_rows)
    LOGGER.info("Base legítima finalizada: %s mensagens.", len(final_rows))
    print(f"Base final: {output} ({len(final_rows)} mensagens)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser("scan", help="Gera candidatos anonimizados para revisão.")
    scan_parser.add_argument("--input", type=Path, nargs="+", required=True)
    scan_parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/private/legitimos/legitimos_candidatos.csv"),
    )
    scan_parser.add_argument("--reserve", type=int, default=400)
    scan_parser.add_argument("--minimum-length", type=int, default=50)

    final_parser = subparsers.add_parser("finalize", help="Valida a revisão e gera os 300 legítimos.")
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

    args = parser.parse_args()
    if args.command == "scan":
        scan(args.input, args.output, args.reserve, args.minimum_length)
    else:
        finalize(args.input, args.output, args.target)


if __name__ == "__main__":
    setup_logging()
    LOGGER.info("Iniciando script prepare_legitimate_mailbox.")

    error: BaseException
    try:
        main()
    except KeyboardInterrupt:
        LOGGER.warning("Script interrompido pelo usuário.")
        raise
    except SystemExit as error:
        if error.code:
            LOGGER.error("Script encerrado por validação.")
        raise
    except Exception as error:
        LOGGER.error("Falha no script (%s).", type(error).__name__)
        raise
    else:
        LOGGER.info("Script prepare_legitimate_mailbox concluído.")
