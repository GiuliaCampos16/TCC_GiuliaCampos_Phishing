import pytest

from tcc_phishing.llm_model import parse_json_response


def test_parses_json_even_with_prefix():
    result = parse_json_response(
        'Resposta: {"classe":"phishing","confianca":0.82,"acao_solicitada":"clicar","indicios":["urgência"]}'
    )
    assert result["classe"] == "phishing"
    assert result["confianca"] == 0.82


def test_rejects_unknown_class():
    with pytest.raises(ValueError):
        parse_json_response('{"classe":"spam","confianca":0.5}')

