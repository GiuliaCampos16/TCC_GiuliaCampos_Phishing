"""Preparo compartilhado de uma mensagem para CLI e interface Streamlit."""

from __future__ import annotations

import pandas as pd

from .anonymize import anonymize_text
from .email_parser import ParsedEmail
from .features import extract_technical_features


def prepare_prediction_row(
    parsed: ParsedEmail, *, include_metadata: bool = True
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Extrai sinais antes do mascaramento e preserva os formatos de cada consumidor."""

    technical: dict[str, float] = extract_technical_features(parsed)
    subject: str = anonymize_text(parsed.subject, parsed.known_names)
    body: str = anonymize_text(parsed.body_text, parsed.known_names)
    row: dict[str, str | float] = {}

    if include_metadata:
        row["record_id"] = "interactive"
        row["subject"] = subject
        row["body_text"] = body

    row["text"] = f"{subject}\n{body}".strip()
    row.update(technical)
    return pd.DataFrame([row]), technical
