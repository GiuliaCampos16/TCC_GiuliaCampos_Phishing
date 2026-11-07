"""Extração offline de atributos técnicos de mensagens."""

from __future__ import annotations

from typing import Any

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import ipaddress
import math
import re
from collections import Counter
from email.utils import parseaddr
from html.parser import HTMLParser
from urllib.parse import urlparse

from logging import Logger

from .email_parser import ParsedEmail
from .logging_utils import get_logger

LOGGER: Logger = get_logger(__name__)


URL_RE: re.Pattern[str] = re.compile(r"(?i)\b(?:https?|hxxps?)://[^\s<>\"']+")
BASE64_BLOCK_RE: re.Pattern[str] = re.compile(
    r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{80,}={0,2}(?![A-Za-z0-9+/])"
)


class HTMLSignalParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hrefs: list[tuple[str, str]] = []
        self.forms: int = 0
        self.password_inputs: int = 0
        self.scripts: int = 0
        self.iframes: int = 0
        self._anchor_href: str | None = None
        self._anchor_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attributes: dict[str, str] = {}
        key: str
        value: str | None
        for key, value in attrs:
            attributes[key.lower()] = value or ""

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
    parser: HTMLSignalParser = HTMLSignalParser()
    try:
        parser.feed(html or "")
        parser.close()
    except Exception:
        LOGGER.debug("HTML incompleto; preservando os sinais já extraídos.")

    return parser


def _normalized_url(url: str) -> str:
    return re.sub(r"(?i)^hxxp", "http", url.strip().rstrip(".,);]"))


def _host(url: str) -> str:
    try:
        return (urlparse(_normalized_url(url)).hostname or "").lower().strip(".")
    except ValueError:
        return ""


def _address_domain(header: str) -> str:
    address: str = parseaddr(header or "")[1]
    if "@" in address:
        return address.rsplit("@", 1)[-1].lower()

    return ""


def _base_domain(host: str) -> str:
    """Aproxima o domínio registrável sem consultas de rede.

    Não substitui uma Public Suffix List completa, mas é determinístico e
    suficiente para produzir sinal de divergência. A limitação é registrada
    na monografia.
    """

    labels: list[str] = []
    label: str
    for label in host.split("."):
        if label:
            labels.append(label)

    if len(labels) < 2:
        return host

    common_second_level: set[str] = {"com", "org", "net", "gov", "edu", "co"}
    size: int = 2
    if len(labels) >= 3 and labels[-2] in common_second_level:
        size = 3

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

    counts: Counter[str] = Counter(value)
    length: int = len(value)
    entropy_terms: list[float] = []
    count: int
    probability: float
    for count in counts.values():
        probability = count / length
        entropy_terms.append(probability * math.log2(probability))

    # sum conserva a acumulação numérica do código anterior. Substituí-lo por
    # += mudaria os últimos bits em versões com soma compensada de floats.
    return -sum(entropy_terms)


def _auth_status(auth_results: str, protocol: str) -> int:
    match: re.Match[str] | None = re.search(
        rf"(?i)\b{re.escape(protocol)}\s*=\s*(pass|fail|softfail|neutral|none|temperror|permerror)",
        auth_results,
    )
    if not match:
        return -1  # ausente/desconhecido

    if match.group(1).lower() == "pass":
        return 1

    return 0


def _anchor_mismatch(href: str, text: str) -> bool:
    visible_urls: list[Any] = URL_RE.findall(text or "")
    if not visible_urls:
        return False

    href_domain: str = _base_domain(_host(href))
    item: str
    for item in visible_urls:
        if _base_domain(_host(item)) != href_domain:
            return True

    return False


def extract_technical_features(parsed: ParsedEmail) -> dict[str, float]:
    """Extrai apenas metadados e estrutura, sem fazer requisições externas."""

    html_signals: HTMLSignalParser = _safe_html_signals(parsed.body_html)
    urls: list[Any] = URL_RE.findall(
        "\n".join([parsed.subject, parsed.body_text, parsed.body_html])
    )
    href: str
    anchor_text: str
    for href, anchor_text in html_signals.hrefs:
        if href:
            urls.append(href)

    # Mantém a ordem da primeira ocorrência: a mesma URL pode estar no corpo e
    # no href. Não consultar os destinos é parte do contrato offline do projeto.
    unique_urls: dict[str, None] = {}
    url: str
    for url in urls:
        unique_urls[_normalized_url(url)] = None

    urls = list(unique_urls)

    hosts: list[str] = []
    host: str
    for url in urls:
        host = _host(url)
        if host:
            hosts.append(host)

    from_domain: str = _base_domain(_address_domain(parsed.from_header))
    reply_domain: str = _base_domain(_address_domain(parsed.reply_to))
    return_domain: str = _base_domain(_address_domain(parsed.return_path))

    url_signals: dict[str, float] = _url_signals(urls, hosts, html_signals.hrefs)
    url_signals.update(_message_structure_signals(parsed, html_signals))
    url_signals.update(
        {
            "tech_from_reply_mismatch": float(
                bool(from_domain and reply_domain and from_domain != reply_domain)
            ),
            "tech_from_return_mismatch": float(
                bool(from_domain and return_domain and from_domain != return_domain)
            ),
            "tech_spf": float(_auth_status(parsed.authentication_results, "spf")),
            "tech_dkim": float(_auth_status(parsed.authentication_results, "dkim")),
            "tech_dmarc": float(_auth_status(parsed.authentication_results, "dmarc")),
        }
    )
    return url_signals


def _url_signals(
    urls: list[str], hosts: list[str], anchors: list[tuple[str, str]]
) -> dict[str, float]:
    """Resume URLs sem mudar a ordem das somas usadas no cálculo original."""

    maximum_length: int = 0
    url_entropies: list[float] = []
    ip_count: int = 0
    punycode_count: int = 0
    mismatch_count: int = 0
    url: str
    host: str
    href: str
    visible_text: str

    for url in urls:
        maximum_length = max(maximum_length, len(url))
        url_entropies.append(_entropy(url))

    for host in hosts:
        if _is_ip(host):
            ip_count += 1

        if "xn--" in host:
            punycode_count += 1

    for href, visible_text in anchors:
        if _anchor_mismatch(href, visible_text):
            mismatch_count += 1

    return {
        "tech_url_count": float(len(urls)),
        "tech_unique_domain_count": float(len(set(hosts))),
        "tech_max_url_length": float(maximum_length),
        "tech_mean_url_entropy": float(sum(url_entropies) / max(len(urls), 1)),
        "tech_ip_url_count": float(ip_count),
        "tech_punycode_count": float(punycode_count),
        "tech_anchor_mismatch_count": float(mismatch_count),
    }


def _message_structure_signals(
    parsed: ParsedEmail, html_signals: HTMLSignalParser
) -> dict[str, float]:
    """Conta somente estrutura e extensões; não lê o conteúdo dos anexos."""

    suspicious_extensions: set[str] = {
        ".exe",
        ".js",
        ".vbs",
        ".scr",
        ".iso",
        ".html",
        ".htm",
        ".zip",
        ".rar",
    }
    suspicious_count: int = 0
    extension: str
    for extension in parsed.attachment_extensions:
        if extension in suspicious_extensions:
            suspicious_count += 1

    return {
        "tech_form_count": float(html_signals.forms),
        "tech_password_input_count": float(html_signals.password_inputs),
        "tech_script_count": float(html_signals.scripts),
        "tech_iframe_count": float(html_signals.iframes),
        "tech_base64_block_count": float(
            len(BASE64_BLOCK_RE.findall(parsed.body_html))
        ),
        "tech_html_to_text_ratio": float(
            len(parsed.body_html) / max(len(parsed.body_text), 1)
        ),
        "tech_attachment_count": float(len(parsed.attachment_extensions)),
        "tech_suspicious_attachment_count": float(suspicious_count),
    }


def explain_technical_features(features: dict[str, float]) -> list[str]:
    """Gera explicações factuais, sem afirmar causalidade."""

    messages: list[str] = []
    checks: list[tuple[str, str]] = [
        ("tech_from_reply_mismatch", "O domínio de Reply-To diverge do remetente."),
        ("tech_from_return_mismatch", "O Return-Path diverge do remetente."),
        (
            "tech_anchor_mismatch_count",
            "Há link cujo texto visível aponta para outro domínio.",
        ),
        ("tech_password_input_count", "O HTML contém campo de senha."),
        ("tech_form_count", "O HTML contém formulário."),
        ("tech_ip_url_count", "Há URL baseada diretamente em endereço IP."),
        ("tech_punycode_count", "Há domínio em punycode."),
        ("tech_suspicious_attachment_count", "Há anexo com extensão de maior risco."),
    ]
    message: str
    key: str
    for key, message in checks:
        if features.get(key, 0) > 0:
            messages.append(message)

    protocol: str
    for protocol in ("spf", "dkim", "dmarc"):
        if features.get(f"tech_{protocol}") == 0:
            messages.append(f"{protocol.upper()} não apresentou resultado 'pass'.")

    return messages
