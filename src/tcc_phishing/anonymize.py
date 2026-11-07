"""Anonimização conservadora de textos de e-mail.

O módulo evita dependências pesadas para funcionar tanto no Windows quanto no
Colab. Ele não promete anonimização perfeita: a saída deve ser auditada antes
de qualquer publicação. Atributos técnicos devem ser extraídos antes desta etapa.
"""

from __future__ import annotations


import re
import unicodedata
from collections.abc import Iterable

URL_RE: re.Pattern[str] = re.compile(r"(?i)\b(?:https?|hxxps?)://[^\s<>\"]+")
EMAIL_RE: re.Pattern[str] = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
CPF_RE: re.Pattern[str] = re.compile(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)")
PHONE_RE: re.Pattern[str] = re.compile(
    r"(?<!\d)(?:\+?55\s*)?(?:\(?\d{2}\)?\s*)?(?:9\s*)?\d{4}[-.\s]?\d{4}(?!\d)"
)
LONG_ID_RE: re.Pattern[str] = re.compile(r"(?<!\w)\d{8,}(?!\w)")
IP_RE: re.Pattern[str] = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
WHITESPACE_RE: re.Pattern[str] = re.compile(r"[ \t\f\v]+")


def _fold(value: str) -> str:
    characters: list[str] = []
    character: str
    for character in unicodedata.normalize("NFKD", value.casefold()):
        if not unicodedata.combining(character):
            characters.append(character)

    return "".join(characters)


def anonymize_text(text: str, known_values: Iterable[str] = ()) -> str:
    """Substitui identificadores comuns por marcadores sem destruir a frase.

    ``known_values`` recebe nomes/endereços obtidos dos cabeçalhos. Valores com
    menos de três caracteres não são substituídos para evitar falsos positivos.
    """

    result: str = text or ""
    result = URL_RE.sub("<URL>", result)
    result = EMAIL_RE.sub("<EMAIL>", result)
    result = CPF_RE.sub("<CPF>", result)
    result = PHONE_RE.sub("<TELEFONE>", result)
    result = IP_RE.sub("<IP>", result)
    result = LONG_ID_RE.sub("<IDENTIFICADOR>", result)

    # Ordenar por tamanho impede que um nome curto consuma parte de outro.
    unique_values: set[str] = set()
    value: str
    for value in known_values:
        if value and len(value.strip()) >= 3:
            unique_values.add(value.strip())

    values: list[str] = sorted(unique_values, key=len, reverse=True)
    for value in values:
        # A comparação literal evita interpretar caracteres do nome como regex.
        result = re.sub(re.escape(value), "<PESSOA>", result, flags=re.IGNORECASE)

    result = WHITESPACE_RE.sub(" ", result)
    return result.strip()


def normalize_for_deduplication(text: str) -> str:
    """Normaliza conteúdo para hashes e agrupamento de campanhas."""

    folded: str = _fold(anonymize_text(text))
    folded = re.sub(r"<[^>]+>", " token ", folded)
    folded = re.sub(r"\d+", " numero ", folded)
    folded = re.sub(r"[^a-z0-9\s]", " ", folded)
    return " ".join(folded.split())
