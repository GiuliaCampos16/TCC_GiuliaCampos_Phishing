from __future__ import annotations

from tcc_phishing.email_parser import parse_eml_bytes
from tcc_phishing.features import extract_technical_features

from .test_email_parser import EML


def test_extracts_offline_technical_signals() -> None:
    features: dict[str, float] = extract_technical_features(parse_eml_bytes(EML))
    assert features["tech_url_count"] >= 2
    assert features["tech_ip_url_count"] == 1
    assert features["tech_form_count"] == 1
    assert features["tech_password_input_count"] == 1
    assert features["tech_script_count"] == 1
    assert features["tech_anchor_mismatch_count"] == 1
    assert features["tech_from_reply_mismatch"] == 1
    assert features["tech_spf"] == 0
