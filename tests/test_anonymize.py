from __future__ import annotations

from tcc_phishing.anonymize import anonymize_text, normalize_for_deduplication


def test_anonymizes_common_identifiers() -> None:
    text: str = (
        "Giulia, escreva para pessoa@example.com ou (21) 99999-8888. CPF 123.456.789-00. https://x.test/a"
    )
    result: str = anonymize_text(text, known_values=["Giulia"])
    assert "Giulia" not in result
    assert "pessoa@example.com" not in result
    assert "99999" not in result
    assert "123.456" not in result
    assert "https://" not in result
    assert "<PESSOA>" in result
    assert "<URL>" in result


def test_normalization_collapses_variable_numbers() -> None:
    first: str = normalize_for_deduplication("Seu protocolo é 123456")
    second: str = normalize_for_deduplication("Seu protocolo é 987654")
    assert first == second
