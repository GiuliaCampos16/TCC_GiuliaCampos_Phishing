from __future__ import annotations

from typing import Any

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import pytest

from tcc_phishing.llm_model import parse_json_response


def test_parses_json_even_with_prefix() -> None:
    result: dict[str, Any] = parse_json_response(
        'Resposta: {"classe":"phishing","confianca":0.82,"acao_solicitada":"clicar","indicios":["urgência"]}'
    )
    assert result["classe"] == "phishing"
    assert result["confianca"] == 0.82


def test_rejects_unknown_class() -> None:
    with pytest.raises(ValueError):
        parse_json_response('{"classe":"spam","confianca":0.5}')
