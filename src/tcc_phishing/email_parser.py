"""Leitura segura de e-mails sem abrir links nem executar anexos."""

from __future__ import annotations

import hashlib
import mailbox
import re
from dataclasses import asdict, dataclass, field
from email import policy
from email.header import decode_header, make_header
from email.message import Message
from email.parser import BytesParser
from email.utils import getaddresses, parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterator


@dataclass(slots=True)
class ParsedEmail:
    subject: str = ""
    body_text: str = ""
    body_html: str = ""
    from_header: str = ""
    reply_to: str = ""
    return_path: str = ""
    authentication_results: str = ""
    date: str = ""
    message_id_hash: str = ""
    known_names: list[str] = field(default_factory=list)
    attachment_extensions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


class HTMLTextExtractor(HTMLParser):
    """Extrai apenas texto visível; scripts e estilos são ignorados."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._ignored_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style", "noscript"}:
            self._ignored_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript"} and self._ignored_depth:
            self._ignored_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self._ignored_depth and data.strip():
            self.parts.append(data.strip())

    def text(self) -> str:
        return " ".join(self.parts)


def decode_mime_header(value: str | None) -> str:
    if not value:
        return ""
    try:
        return str(make_header(decode_header(value)))
    except (LookupError, UnicodeDecodeError):
        return str(value)


def html_to_text(html: str) -> str:
    parser = HTMLTextExtractor()
    try:
        parser.feed(html or "")
        parser.close()
        return re.sub(r"\s+", " ", unescape(parser.text())).strip()
    except Exception:
        # Conteúdo malformado não deve interromper a preparação da base.
        return re.sub(r"<[^>]+>", " ", html or "")


def _payload_text(part: Message) -> str:
    try:
        return part.get_content()
    except (LookupError, UnicodeDecodeError, AttributeError):
        payload = part.get_payload(decode=True) or b""
        charset = part.get_content_charset() or "utf-8"
        return payload.decode(charset, errors="replace")


def _parse_date(value: str | None) -> str:
    if not value:
        return ""
    try:
        return parsedate_to_datetime(value).isoformat()
    except (TypeError, ValueError, OverflowError):
        return ""


def _known_names(message: Message) -> list[str]:
    names: list[str] = []
    for header in ("from", "to", "cc", "reply-to"):
        for name, address in getaddresses(message.get_all(header, [])):
            decoded_name = decode_mime_header(name).strip()
            if decoded_name:
                names.append(decoded_name)
            if address:
                names.append(address)
    return names


def parse_message(message: Message) -> ParsedEmail:
    """Converte uma mensagem MIME em dados; anexos são somente contabilizados."""

    plain_parts: list[str] = []
    html_parts: list[str] = []
    extensions: list[str] = []

    parts = message.walk() if message.is_multipart() else [message]
    for part in parts:
        content_type = part.get_content_type().lower()
        disposition = (part.get_content_disposition() or "").lower()
        filename = decode_mime_header(part.get_filename())
        if disposition == "attachment" or filename:
            suffix = Path(filename).suffix.lower() if filename else ""
            extensions.append(suffix or "<sem_extensao>")
            continue
        if content_type == "text/plain":
            plain_parts.append(_payload_text(part))
        elif content_type == "text/html":
            html_parts.append(_payload_text(part))

    html = "\n".join(html_parts)
    body = "\n".join(part for part in plain_parts if part.strip())
    if not body.strip() and html:
        body = html_to_text(html)

    message_id = decode_mime_header(message.get("message-id"))
    if not message_id:
        fallback = (decode_mime_header(message.get("subject")) + body[:1000]).encode(
            "utf-8", errors="replace"
        )
        message_id = hashlib.sha256(fallback).hexdigest()

    return ParsedEmail(
        subject=decode_mime_header(message.get("subject")),
        body_text=body.strip(),
        body_html=html,
        from_header=decode_mime_header(message.get("from")),
        reply_to=decode_mime_header(message.get("reply-to")),
        return_path=decode_mime_header(message.get("return-path")),
        authentication_results="; ".join(message.get_all("authentication-results", [])),
        date=_parse_date(message.get("date")),
        message_id_hash=hashlib.sha256(message_id.encode("utf-8", errors="replace")).hexdigest(),
        known_names=_known_names(message),
        attachment_extensions=extensions,
    )


def parse_eml_bytes(content: bytes) -> ParsedEmail:
    message = BytesParser(policy=policy.default).parsebytes(content)
    return parse_message(message)


def parse_eml(path: str | Path) -> ParsedEmail:
    with Path(path).open("rb") as handle:
        return parse_eml_bytes(handle.read())


def iter_mbox(path: str | Path) -> Iterator[ParsedEmail]:
    """Itera um mbox sem modificar o arquivo original."""

    box = mailbox.mbox(path, create=False)
    try:
        for message in box:
            yield parse_message(message)
    finally:
        box.close()

