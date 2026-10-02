"""Extração offline de atributos técnicos de mensagens."""

from __future__ import annotations

import ipaddress
import math
import re
from collections import Counter
from email.utils import parseaddr
from html.parser import HTMLParser
from urllib.parse import urlparse

from .email_parser import ParsedEmail


URL_RE = re.compile(r"(?i)\b(?:https?|hxxps?)://[^\s<>\"']+")
BASE64_BLOCK_RE = re.compile(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{80,}={0,2}(?![A-Za-z0-9+/])")


class HTMLSignalParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hrefs: list[tuple[str, str]] = []
        self.forms = 0
        self.password_inputs = 0
        self.scripts = 0
        self.iframes = 0
        self._anchor_href: str | None = None
        self._anchor_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attributes = {key.lower(): value or "" for key, value in attrs}
        if tag == "a":
            self._anchor_href = attributes.get("href", "")
            self._anchor_text = []
        elif tag == "form":
            self.forms += 1
        elif tag == "input" and attributes.get("type", "").lower() == "password":
            self.password_inputs += 1
        elif tag == "script":
            self.scripts += 1
        elif tag == "iframe":
            self.iframes += 1

    def handle_data(self, data: str) -> None:
        if self._anchor_href is not None:
            self._anchor_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._anchor_href is not None:
            self.hrefs.append((self._anchor_href, " ".join(self._anchor_text).strip()))
            self._anchor_href = None
            self._anchor_text = []


def _safe_html_signals(html: str) -> HTMLSignalParser:
    parser = HTMLSignalParser()
    try:
        parser.feed(html or "")
        parser.close()
    except Exception:
        pass
    return parser


def _normalized_url(url: str) -> str:
    return re.sub(r"(?i)^hxxp", "http", url.strip().rstrip(".,);]"))


def _host(url: str) -> str:
    try:
        return (urlparse(_normalized_url(url)).hostname or "").lower().strip(".")
    except ValueError:
        return ""


def _address_domain(header: str) -> str:
    address = parseaddr(header or "")[1]
    return address.rsplit("@", 1)[-1].lower() if "@" in address else ""


def _base_domain(host: str) -> str:
    """Aproxima o domínio registrável sem consultas de rede.

    Não substitui uma Public Suffix List completa, mas é determinístico e
    suficiente para produzir sinal de divergência. A limitação é registrada
    na monografia.
    """

    labels = [label for label in host.split(".") if label]
    if len(labels) < 2:
        return host
    common_second_level = {"com", "org", "net", "gov", "edu", "co"}
    size = 3 if len(labels) >= 3 and labels[-2] in common_second_level else 2
    return ".".join(labels[-size:])


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _entropy(value: str) -> float:
    if not value:
        return 0.0
    counts = Counter(value)
    length = len(value)
    return -sum((count / length) * math.log2(count / length) for count in counts.values())


def _auth_status(auth_results: str, protocol: str) -> int:
    match = re.search(rf"(?i)\b{re.escape(protocol)}\s*=\s*(pass|fail|softfail|neutral|none|temperror|permerror)", auth_results)
    if not match:
        return -1  # ausente/desconhecido
    return 1 if match.group(1).lower() == "pass" else 0


def _anchor_mismatch(href: str, text: str) -> bool:
    visible_urls = URL_RE.findall(text or "")
    if not visible_urls:
        return False
    href_domain = _base_domain(_host(href))
    return any(_base_domain(_host(item)) != href_domain for item in visible_urls)


def extract_technical_features(parsed: ParsedEmail) -> dict[str, float]:
    """Extrai apenas metadados e estrutura, sem fazer requisições externas."""

    html_signals = _safe_html_signals(parsed.body_html)
    urls = URL_RE.findall("\n".join([parsed.subject, parsed.body_text, parsed.body_html]))
    urls.extend(href for href, _ in html_signals.hrefs if href)
    urls = list(dict.fromkeys(_normalized_url(url) for url in urls))
    hosts = [host for host in (_host(url) for url in urls) if host]

    from_domain = _base_domain(_address_domain(parsed.from_header))
    reply_domain = _base_domain(_address_domain(parsed.reply_to))
    return_domain = _base_domain(_address_domain(parsed.return_path))
    suspicious_extensions = {".exe", ".js", ".vbs", ".scr", ".iso", ".html", ".htm", ".zip", ".rar"}

    return {
        "tech_url_count": float(len(urls)),
        "tech_unique_domain_count": float(len(set(hosts))),
        "tech_max_url_length": float(max((len(url) for url in urls), default=0)),
        "tech_mean_url_entropy": float(sum(_entropy(url) for url in urls) / max(len(urls), 1)),
        "tech_ip_url_count": float(sum(_is_ip(host) for host in hosts)),
        "tech_punycode_count": float(sum("xn--" in host for host in hosts)),
        "tech_anchor_mismatch_count": float(sum(_anchor_mismatch(href, text) for href, text in html_signals.hrefs)),
        "tech_form_count": float(html_signals.forms),
        "tech_password_input_count": float(html_signals.password_inputs),
        "tech_script_count": float(html_signals.scripts),
        "tech_iframe_count": float(html_signals.iframes),
        "tech_base64_block_count": float(len(BASE64_BLOCK_RE.findall(parsed.body_html))),
        "tech_html_to_text_ratio": float(len(parsed.body_html) / max(len(parsed.body_text), 1)),
        "tech_attachment_count": float(len(parsed.attachment_extensions)),
        "tech_suspicious_attachment_count": float(
            sum(extension in suspicious_extensions for extension in parsed.attachment_extensions)
        ),
        "tech_from_reply_mismatch": float(bool(from_domain and reply_domain and from_domain != reply_domain)),
        "tech_from_return_mismatch": float(bool(from_domain and return_domain and from_domain != return_domain)),
        "tech_spf": float(_auth_status(parsed.authentication_results, "spf")),
        "tech_dkim": float(_auth_status(parsed.authentication_results, "dkim")),
        "tech_dmarc": float(_auth_status(parsed.authentication_results, "dmarc")),
    }


def explain_technical_features(features: dict[str, float]) -> list[str]:
    """Gera explicações factuais, sem afirmar causalidade."""

    messages: list[str] = []
    checks = [
        ("tech_from_reply_mismatch", "O domínio de Reply-To diverge do remetente."),
        ("tech_from_return_mismatch", "O Return-Path diverge do remetente."),
        ("tech_anchor_mismatch_count", "Há link cujo texto visível aponta para outro domínio."),
        ("tech_password_input_count", "O HTML contém campo de senha."),
        ("tech_form_count", "O HTML contém formulário."),
        ("tech_ip_url_count", "Há URL baseada diretamente em endereço IP."),
        ("tech_punycode_count", "Há domínio em punycode."),
        ("tech_suspicious_attachment_count", "Há anexo com extensão de maior risco."),
    ]
    for key, message in checks:
        if features.get(key, 0) > 0:
            messages.append(message)
    for protocol in ("spf", "dkim", "dmarc"):
        if features.get(f"tech_{protocol}") == 0:
            messages.append(f"{protocol.upper()} não apresentou resultado 'pass'.")
    return messages
