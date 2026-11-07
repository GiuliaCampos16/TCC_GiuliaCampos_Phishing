from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import tcc_phishing.email_parser

from tcc_phishing.email_parser import parse_eml_bytes

EML: bytes = b"""From: \"Maria Silva\" <maria@example.com>
To: Giulia <giulia@example.net>
Reply-To: suporte@outro-dominio.test
Return-Path: <bounce@outro-dominio.test>
Authentication-Results: mx.example; spf=fail; dkim=none; dmarc=fail
Subject: =?utf-8?q?Atualiza=C3=A7=C3=A3o_urgente?=
Message-ID: <abc@example.com>
Date: Tue, 19 Sep 2023 18:35:49 +0000
MIME-Version: 1.0
Content-Type: multipart/alternative; boundary=abc

--abc
Content-Type: text/plain; charset=utf-8

Clique em https://192.0.2.1/login para confirmar sua senha.
--abc
Content-Type: text/html; charset=utf-8

<html><form><input type="password"><a href="https://evil.test/login">https://banco.test</a><script>bad()</script></form></html>
--abc--
"""


def test_parser_decodes_subject_and_does_not_return_script_as_text() -> None:
    parsed: tcc_phishing.email_parser.ParsedEmail = parse_eml_bytes(EML)
    assert parsed.subject == "Atualização urgente"
    assert "192.0.2.1" in parsed.body_text
    assert "bad()" not in parsed.body_text
    assert parsed.message_id_hash
    assert "Maria Silva" in parsed.known_names
