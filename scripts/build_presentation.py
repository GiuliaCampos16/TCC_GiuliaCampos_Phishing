"""Gera slides editáveis (OOXML) e PDF, sem alterar o anteprojeto.

Dependências: Pillow (medição de texto) e XeLaTeX (PDF). Os dois formatos
compartilham conteúdo e coordenadas; nenhuma captura de slide entra no PPTX.
Uso: python scripts/build_presentation.py
"""

from __future__ import annotations

from typing import Any, TYPE_CHECKING, TypedDict

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


if TYPE_CHECKING:
    import xml.etree.ElementTree

import argparse
import hashlib
import re
import shutil
import subprocess
import tempfile
from logging import Logger
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageFont, ImageOps

from tcc_phishing.logging_utils import (
    get_logger,
    run_logged_script,
    warn_before_overwrite,
)

LOGGER: Logger = get_logger("scripts.build_presentation")


class Slide(TypedDict, total=False):
    """Estrutura comum; cada elemento OOXML possui campos heterogêneos próprios."""

    section: str
    title: str
    elements: list[dict[str, Any]]
    notes: str


ROOT: Path = Path(__file__).resolve().parents[1]
OUT: Path = ROOT / "anteprojeto"
SOURCE_DIR: Path = OUT
LOGO: Path = OUT / "imagens/logouerj.png"
STEM: str = "APRESENTACAO_ANTEPROJETO"
H: int
W: int
W, H = 960, 540
SKY: str
BLUE: str
NAVY: str
NAVY, BLUE, SKY = "102F49", "246C9B", "A8D7F5"
WHITE: str
PAPER: str
ICE: str
ICE, PAPER, WHITE = "E5F1FA", "F5F8FC", "FFFFFF"
LINE: str
MUTED: str
MUTED, LINE = "536B7E", "D3E2EE"
TITLE: str = (
    "Detecção de phishing em e-mails em português: uma avaliação de modelos de linguagem"
)
FONT_DIR: Path = Path("C:/Windows/Fonts")
SLIDES: list[Slide] = []


def slide(section: str, title: str | None = None) -> Slide:
    s: Slide = {"section": section, "title": title or TITLE, "elements": []}
    SLIDES.append(s)
    box(s, 0, 0, W, H, PAPER)
    if title:
        text(s, 40, 23, 710, "UERJ  /  FACULDADE DE ENGENHARIA", 11, MUTED, True)
        image(s, 873, 17, 43, 43)
        text(s, 40, 74, 860, title, 30, NAVY, True)
        box(s, 40, 125, 46, 4, SKY)
        line(s, 40, 498, 920, 498, LINE)
        text(s, 40, 513, 640, "Giulia Campos de Souza  ·  Anteprojeto", 10, MUTED)
        text(s, 790, 513, 130, f"{len(SLIDES):02d} / 12", 10, BLUE, True, "right")

    return s


def box(
    s: Slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str = WHITE,
    border: str | None = None,
    radius: float = 0,
) -> None:
    s["elements"].append(
        dict(kind="box", x=x, y=y, w=w, h=h, fill=fill, border=border, radius=radius)
    )


def image(s: Slide, x: float, y: float, w: float, h: float) -> None:
    s["elements"].append(dict(kind="image", x=x, y=y, w=w, h=h))


def line(
    s: Slide,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = BLUE,
    arrow: bool = False,
    width: float = 1.4,
) -> None:
    s["elements"].append(
        dict(
            kind="line",
            x=x1,
            y=y1,
            w=x2 - x1,
            h=y2 - y1,
            color=color,
            arrow=arrow,
            width=width,
        )
    )


def wrap(value: str, width: float, size: float, bold: bool) -> list[str]:
    if bold:
        font_filename: str = "arialbd.ttf"
    else:
        font_filename = "arial.ttf"

    font: ImageFont.FreeTypeFont = ImageFont.truetype(
        str(FONT_DIR / (font_filename)), round(size * 4)
    )
    result: list[str] = []
    paragraph: str
    for paragraph in value.split("\n"):
        current: str = ""
        word: str
        for word in paragraph.split():
            candidate: str = f"{current} {word}".strip()
            if current and font.getlength(candidate) / 4 > width - 3:
                result.append(current)
                current = word
            else:
                current = candidate

        result.append(current)

    return result


def text(
    s: Slide,
    x: float,
    y: float,
    w: float,
    value: str,
    size: float = 20,
    color: str = NAVY,
    bold: bool = False,
    align: str = "left",
) -> float:
    lines: list[str] = wrap(value, w, size, bold)
    h: float = len(lines) * size * 1.22 + 3
    if x < 0 or x + w > W + 0.1 or y < 0 or y + h > H + 0.1:
        raise ValueError(f"Texto fora do slide {len(SLIDES)}: {value}")

    s["elements"].append(
        dict(
            kind="text",
            x=x,
            y=y,
            w=w,
            h=h,
            lines=lines,
            size=size,
            color=color,
            bold=bold,
            align=align,
        )
    )
    return h


def tag(
    s: Slide, x: float, y: float, label: str, w: float = 190, dark: bool = False
) -> None:
    if dark:
        background_color: str = NAVY
    else:
        background_color = ICE

    box(s, x, y, w, 25, background_color, radius=5)
    if dark:
        label_color: str = SKY
    else:
        label_color = BLUE

    text(s, x + 10, y + 5, w - 20, label, 10, label_color, True)


def card(
    s: Slide,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    body: str,
    dark: bool = False,
    size: float = 20,
) -> None:
    if dark:
        card_color: str = NAVY
    else:
        card_color = WHITE

    box(s, x, y, w, h, card_color, radius=9)
    box(s, x + 20, y + 22, 28, 3, SKY)
    if dark:
        heading_color: str = WHITE
    else:
        heading_color = NAVY

    text(s, x + 20, y + 41, w - 40, label, 20, heading_color, True)
    if dark:
        body_color: str = ICE
    else:
        body_color = MUTED

    text(s, x + 20, y + 84, w - 40, body, size, body_color)


def content() -> None:
    """Monta os doze slides na ordem original, com cada página em seu auxiliar."""
    _build_cover_slide()
    _build_motivation_slide()
    _build_proposal_slide()
    _build_foundations_slide()
    _build_related_work_slide()
    _build_architecture_slide()
    _build_dataset_slide()
    _build_preparation_slide()
    _build_evaluation_slide()
    _build_schedule_slide()
    _build_contributions_slide()
    _build_bibliography_slide()


def _build_cover_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide("Capa")
    box(slide_data, 0, 0, 708, H, NAVY)
    box(slide_data, 708, 0, 252, H, WHITE)
    text(
        slide_data,
        46,
        36,
        615,
        "UNIVERSIDADE DO ESTADO DO RIO DE JANEIRO",
        12,
        WHITE,
        True,
    )
    text(slide_data, 46, 60, 600, "Faculdade de Engenharia", 16, SKY)
    box(slide_data, 46, 115, 55, 4, SKY)
    text(
        slide_data,
        46,
        149,
        610,
        "Detecção de phishing\nem e-mails em português:",
        34,
        WHITE,
        True,
    )
    text(
        slide_data,
        46,
        245,
        610,
        "uma avaliação de\nmodelos de linguagem",
        34,
        SKY,
        True,
    )
    text(slide_data, 46, 397, 275, "ALUNA", 10, SKY, True)
    text(slide_data, 46, 420, 275, "Giulia Campos de Souza", 18, WHITE, True)
    text(slide_data, 347, 397, 313, "ORIENTADOR", 10, SKY, True)
    text(slide_data, 347, 420, 313, "Prof. Thiago Medeiros\nCarvalho", 18, WHITE)
    image(slide_data, 750, 125, 168, 168)
    text(slide_data, 735, 390, 198, "Projeto de Graduação A", 15, NAVY, False, "center")
    text(slide_data, 735, 422, 198, "2026/1", 27, BLUE, True, "center")


def _build_motivation_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide("Motivação", "O desafio não está em uma palavra isolada")
    text(
        slide_data,
        40,
        151,
        860,
        "Mensagens verdadeiras e golpes podem usar a mesma linguagem.",
        23,
        MUTED,
    )
    card(
        slide_data,
        40,
        215,
        430,
        182,
        "Uma entrega urgente",
        "“Urgente: envie o trabalho pelo portal da disciplina.”",
        size=22,
    )
    card(
        slide_data,
        490,
        215,
        430,
        182,
        "Um pedido de dados",
        "“Urgente: informe sua senha para evitar o bloqueio.”",
        dark=True,
        size=22,
    )
    text(
        slide_data,
        55,
        410,
        850,
        "Exemplos fictícios: uma frase, sozinha, não comprova fraude ou legitimidade.",
        13,
        MUTED,
    )
    text(
        slide_data,
        40,
        451,
        870,
        "Como detectar golpes sem acusar mensagens legítimas?",
        24,
        BLUE,
        True,
    )


def _build_proposal_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide(
        "Proposta", "Uma comparação para entender acertos e erros"
    )
    box(slide_data, 40, 151, 880, 112, NAVY, radius=9)
    text(
        slide_data,
        63,
        172,
        830,
        "Em que condições modelos de linguagem leves identificam phishing em e-mails em português?",
        27,
        WHITE,
        True,
    )
    body: str
    title: str
    n: str
    x: int
    for x, n, title, body in [
        (
            40,
            "01",
            "Preparar a base",
            "Mensagens com classes conhecidas: legítimo ou phishing.",
        ),
        (
            340,
            "02",
            "Comparar abordagens",
            "Métodos tradicionais, BERTimbau e generativos leves.",
        ),
        (640, "03", "Entender os erros", "Golpes não detectados e alertas indevidos."),
    ]:
        box(slide_data, x, 286, 280, 184, WHITE, radius=8)
        text(slide_data, x + 18, 303, 240, n, 15, BLUE, True)
        text(slide_data, x + 18, 337, 245, title, 20, NAVY, True)
        text(slide_data, x + 18, 377, 244, body, 19, MUTED)


def _build_foundations_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide("Fundamentação", "Três formas de analisar o mesmo texto")
    text(
        slide_data,
        40,
        151,
        875,
        "PLN: Processamento de Linguagem Natural — análise automática de textos.",
        18,
        MUTED,
    )
    card(
        slide_data,
        40,
        202,
        280,
        233,
        "Tradicionais",
        "Aprendem padrões de palavras.\n\nNaive Bayes\nRegressão Logística\nSVM linear",
        size=18,
    )
    card(
        slide_data,
        340,
        202,
        280,
        233,
        "BERTimbau",
        "Considera palavras em contexto.\n\nModelo pré-treinado em português, ajustado para a classificação.",
        size=18,
    )
    card(
        slide_data,
        640,
        202,
        280,
        233,
        "Generativos leves",
        "LLMs: grandes modelos de linguagem.\n\nRecebem instruções para classificar; versões com pesos abertos.",
        dark=True,
        size=18,
    )
    text(slide_data, 40, 454, 875, "Saída comum: legítimo ou phishing", 22, BLUE, True)


def _build_related_work_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide("Referências", "De onde vem a proposta")
    rows: list[tuple[int, str, str, str]] = [
        (
            155,
            "2019",
            "PHISHING-PT",
            "E-mails em português e comparação de métodos tradicionais. [1]",
        ),
        (
            246,
            "2019",
            "BERT",
            "Representações de palavras que consideram o contexto. [2]",
        ),
        (
            337,
            "2020",
            "BERTimbau",
            "Modelos BERT pré-treinados para o português brasileiro. [3]",
        ),
    ]
    desc: str
    name: str
    year: str
    y: int
    for y, year, name, desc in rows:
        text(slide_data, 40, y + 5, 80, year, 21, BLUE, True)
        text(slide_data, 144, y, 740, name, 22, NAVY, True)
        text(slide_data, 144, y + 34, 750, desc, 18, MUTED)
        line(slide_data, 144, y + 77, 920, y + 77, LINE)

    text(
        slide_data,
        40,
        450,
        875,
        "Nosso recorte: base própria, avaliação de modelos e análise dos erros.",
        21,
        BLUE,
        True,
    )


def _build_architecture_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide("Arquitetura", "Da mensagem à comparação dos modelos")
    tag(slide_data, 40, 151, "PREPARAÇÃO DA BASE", 208)
    items: list[tuple[int, str]] = [
        (40, "Coleta"),
        (268, "Preparação"),
        (496, "Base em português"),
        (724, "Divisão"),
    ]
    label: str
    x: int
    for x, label in items:
        box(slide_data, x, 198, 196, 62, ICE, radius=7)
        text(slide_data, x + 9, 217, 178, label, 18, NAVY, True, "center")

    for x in (236, 464, 692):
        line(slide_data, x + 3, 229, x + 27, 229, BLUE, True)

    line(slide_data, 822, 262, 822, 287, BLUE)
    line(slide_data, 822, 287, 260, 287, BLUE)
    line(slide_data, 260, 287, 260, 316, BLUE, True)
    line(slide_data, 822, 287, 822, 316, BLUE, True)
    box(slide_data, 40, 320, 470, 91, NAVY, radius=8)
    text(slide_data, 61, 337, 428, "Treinamento + validação", 21, WHITE, True)
    text(slide_data, 61, 374, 428, "Preparar e configurar as abordagens", 17, ICE)
    box(slide_data, 610, 320, 310, 91, WHITE, border=LINE, radius=8)
    text(slide_data, 628, 337, 274, "Teste reservado", 21, NAVY, True)
    text(slide_data, 628, 374, 274, "Sem escolher configurações", 17, MUTED)
    line(slide_data, 275, 412, 275, 437, BLUE)
    line(slide_data, 765, 412, 765, 437, BLUE)
    line(slide_data, 275, 437, 765, 437, BLUE)
    line(slide_data, 520, 437, 520, 451, BLUE, True)
    box(slide_data, 278, 454, 484, 31, BLUE, radius=5)
    text(
        slide_data,
        289,
        461,
        462,
        "Classificações → métricas e análise dos erros",
        15,
        WHITE,
        True,
        "center",
    )


def _build_dataset_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide("Base de dados", "Duas classes, duas origens")
    tag(slide_data, 40, 150, "BASE PRINCIPAL", 157)
    card(
        slide_data,
        40,
        196,
        430,
        190,
        "Phishing · Catálogo da RNP",
        "300 transcrições selecionadas\n297 aproveitadas após a preparação",
        size=21,
    )
    card(
        slide_data,
        490,
        196,
        430,
        190,
        "Legítimos · e-mails pessoais",
        "300 mensagens selecionadas\nRevisão manual e proteção dos dados",
        size=21,
    )
    text(
        slide_data,
        60,
        357,
        390,
        "Coleta dos registros mais recentes aos antigos",
        13,
        MUTED,
    )
    text(
        slide_data, 510, 357, 390, "Mensagens pessoais não serão publicadas", 13, MUTED
    )
    box(slide_data, 40, 405, 880, 73, NAVY, radius=8)
    text(slide_data, 62, 421, 280, "597 mensagens", 31, WHITE, True)
    text(slide_data, 395, 431, 497, "297 de phishing + 300 legítimas", 23, SKY, True)


def _build_preparation_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide("Preparação", "Preparar os dados antes de avaliar")
    steps: list[tuple[int, str, str, str]] = [
        (40, "01", "Português", "Selecionar idioma e texto suficiente."),
        (265, "02", "Privacidade", "Mascarar dados pessoais e conferir."),
        (490, "03", "Repetições", "Remover cópias; agrupar semelhantes."),
        (715, "04", "Separação", "Manter cada grupo em um conjunto."),
    ]
    body: str
    title: str
    n: str
    x: int
    for x, n, title, body in steps:
        box(slide_data, x, 157, 205, 164, WHITE, radius=8)
        text(slide_data, x + 15, 173, 175, n, 16, BLUE, True)
        text(slide_data, x + 15, 208, 175, title, 20, NAVY, True)
        text(slide_data, x + 15, 246, 175, body, 17, MUTED)

    dark: bool
    desc: str
    count: str
    for x, count, title, desc, dark in [
        (40, "417", "Treinamento · ~70%", "Aprender padrões", True),
        (340, "90", "Validação · ~15%", "Escolher configurações", False),
        (640, "90", "Teste · ~15%", "Avaliar ao final", False),
    ]:
        if dark:
            background_color: str = NAVY
        else:
            background_color = ICE

        box(slide_data, x, 342, 280, 112, background_color, radius=7)
        if dark:
            label_color: str = SKY
        else:
            label_color = BLUE

        text(slide_data, x + 17, 353, 246, title, 16, label_color, True)
        if dark:
            heading_color: str = WHITE
        else:
            heading_color = NAVY

        text(slide_data, x + 17, 380, 85, count, 36, heading_color, True)
        if dark:
            heading_color = WHITE
        else:
            heading_color = NAVY

        text(slide_data, x + 110, 389, 154, desc, 16, heading_color)

    text(
        slide_data,
        40,
        468,
        880,
        "Evitar cópias entre treino e teste impede uma comparação artificialmente fácil.",
        15,
        MUTED,
    )


def _build_evaluation_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide(
        "Avaliação", "Detectar golpes sem multiplicar falsos alarmes"
    )
    text(
        slide_data,
        40,
        154,
        870,
        "As abordagens serão comparadas nas mesmas mensagens de teste.",
        21,
        MUTED,
    )
    metrics: list[tuple[int, str, str]] = [
        (40, "Recall", "Dos golpes existentes, quantos foram detectados?"),
        (340, "Precisão", "Dos alertas emitidos, quantos estavam corretos?"),
        (640, "F1", "Uma combinação de recall e precisão."),
    ]
    desc: str
    label: str
    x: int
    for x, label, desc in metrics:
        card(slide_data, x, 206, 280, 173, label, desc, dark=x == 640, size=19)

    box(slide_data, 40, 398, 880, 82, ICE, radius=8)
    text(
        slide_data,
        59,
        411,
        840,
        "Além dos números: ler os erros e testar outras fontes",
        20,
        NAVY,
        True,
    )
    text(
        slide_data,
        59,
        447,
        840,
        "Previstos: Phishing Pot (golpes) e Ubuntu-BR (legítimos).",
        18,
        MUTED,
    )


def _build_schedule_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide("Cronograma", "Próximos passos do trabalho")
    tag(slide_data, 40, 151, "PLANEJAMENTO PROVISÓRIO", 230)
    line(slide_data, 61, 228, 899, 228, SKY, width=3)
    periods: list[tuple[int, str, str, str]] = [
        (40, "OUT / 2026", "Anteprojeto", "Apresentação em 23/10 e revisão dos dados."),
        (
            265,
            "NOV–DEZ / 2026",
            "Métodos tradicionais",
            "Estado da arte, experimentos e protótipo.",
        ),
        (
            490,
            "JAN–FEV / 2027",
            "Modelos de linguagem",
            "BERTimbau, LLMs leves e testes externos.",
        ),
        (715, "MAR–ABR / 2027", "Consolidação", "Análise dos erros e redação final."),
    ]
    desc: str
    title: str
    date: str
    x: int
    for x, date, title, desc in periods:
        box(slide_data, x + 16, 222, 12, 12, BLUE, radius=6)
        text(slide_data, x, 253, 205, date, 15, BLUE, True)
        text(slide_data, x, 290, 205, title, 20, NAVY, True)
        text(slide_data, x, 351, 205, desc, 18, MUTED)

    box(slide_data, 40, 430, 880, 49, NAVY, radius=7)
    text(
        slide_data,
        56,
        441,
        848,
        "Escrita ao longo do projeto · Entrega conforme calendário oficial de 2026/2.",
        17,
        WHITE,
    )


def _build_contributions_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide(
        "Contribuições", "Uma base preparada; resultados a investigar"
    )
    box(slide_data, 40, 156, 340, 253, NAVY, radius=9)
    text(slide_data, 62, 179, 295, "JÁ REALIZADO", 12, SKY, True)
    text(slide_data, 62, 226, 295, "597", 67, WHITE, True)
    text(slide_data, 62, 310, 295, "mensagens preparadas", 23, WHITE, True)
    text(slide_data, 62, 352, 295, "Coleta, seleção e organização da base.", 18, ICE)
    text(slide_data, 415, 166, 485, "O QUE PRETENDEMOS PRODUZIR", 12, BLUE, True)
    desc: str
    title: str
    y: int
    for y, title, desc in [
        (203, "Comparação controlada", "Evidências sobre os modelos em português."),
        (278, "Compreensão dos erros", "Quais mensagens confundem cada abordagem."),
        (
            353,
            "Procedimento documentado",
            "Limitações, avaliação e demonstração local.",
        ),
    ]:
        text(slide_data, 415, y, 485, title, 21, NAVY, True)
        text(slide_data, 415, y + 32, 485, desc, 17, MUTED)

    text(
        slide_data,
        40,
        438,
        880,
        "Ainda não há resultados comparativos de desempenho na base real.",
        20,
        BLUE,
        True,
    )
    text(
        slide_data,
        40,
        471,
        880,
        "Limitação a investigar: as duas classes vêm de origens diferentes.",
        14,
        MUTED,
    )


def _build_bibliography_slide() -> None:
    """Monta esta etapa da apresentação preservando conteúdo e coordenadas."""
    slide_data: Slide = slide("Bibliografia", "Referências e fontes de dados")
    refs: list[tuple[int, str, str]] = [
        (
            154,
            "[1] Scaravelli et al. (2019)",
            "PHISHING-PT: base em português e filtragem de phishing.",
        ),
        (
            225,
            "[2] Devlin et al. (2019)",
            "BERT: Pre-training of Deep Bidirectional Transformers.",
        ),
        (
            296,
            "[3] Souza, Nogueira e Lotufo (2020)",
            "BERTimbau: Pretrained BERT Models for Brazilian Portuguese.",
        ),
        (
            367,
            "[4] Chiew, Yong e Tan (2018)",
            "A survey of phishing attacks: Their types, vectors and technical approaches.",
        ),
    ]
    title: str
    author: str
    y: int
    for y, author, title in refs:
        text(slide_data, 40, y, 565, author, 19, NAVY, True)
        text(slide_data, 40, y + 29, 565, title, 15, MUTED)

    box(slide_data, 635, 155, 285, 270, ICE, radius=9)
    text(slide_data, 655, 177, 245, "Fontes das mensagens", 19, NAVY, True)
    text(
        slide_data,
        655,
        224,
        245,
        "Base principal\nCatálogo de Fraudes da RNP\nE-mails pessoais revisados",
        17,
        MUTED,
    )
    text(
        slide_data,
        655,
        320,
        245,
        "Testes externos previstos\nPhishing Pot\nLista Ubuntu-BR",
        17,
        MUTED,
    )
    text(slide_data, 40, 450, 880, "Obrigada!", 25, BLUE, True)


def notes_from_markdown() -> None:
    source: str = (SOURCE_DIR / "ROTEIRO_APRESENTACAO.md").read_text(encoding="utf-8")
    sections: list[str | Any] = re.split(r"^## Slide \d+[^\n]*\n", source, flags=re.M)[
        1:
    ]
    section: str | Any
    s: Slide
    for s, section in zip(SLIDES, sections):
        match: re.Match[str] | None = re.search(
            r"\*\*Notas de fala:\*\*\s*(.*?)(?=\n\*\*Referências|\n---|\n## |\Z)",
            section,
            re.S,
        )
        if match:
            s["notes"] = match.group(1).strip()
        else:
            s["notes"] = ""

    SLIDES[0]["notes"] += "\nA capa identifica o semestre 2026/1, conforme solicitado."
    SLIDES[-1]["notes"] += (
        "\n\n" + source.split("## Referências para montagem e consulta")[-1]
    )


# OOXML: formas e textos nativos, não imagens de slides.
NS_A: str = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_P: str = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_R: str = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
EMU: int = 12700


def emu(n: float) -> str:
    return str(round(n * EMU))


def fill(color: str) -> str:
    return f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'


GROUP: str = (
    '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
)


def xfrm(e: dict[str, Any]) -> str:
    return f'<a:xfrm><a:off x="{emu(e["x"])}" y="{emu(e["y"])}"/><a:ext cx="{emu(e["w"])}" cy="{emu(e["h"])}"/></a:xfrm>'


def shape_xml(e: dict[str, Any], idx: int) -> str:
    kind: str = e["kind"]
    nv: str = (
        f'<p:nvSpPr><p:cNvPr id="{idx}" name="{kind} {idx}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
    )
    if kind == "image":
        return f'<p:pic><p:nvPicPr><p:cNvPr id="{idx}" name="Logo oficial UERJ" descr="Logo da Universidade do Estado do Rio de Janeiro"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="rId2"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{xfrm(e)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'

    if kind == "line":
        # Linhas podem apontar para a esquerda; o OOXML exige dimensões não negativas.
        dy: float
        dx: float
        y: float
        x: float
        x, y, dx, dy = e["x"], e["y"], e["w"], e["h"]
        if dx < 0:
            horizontal_flip: str = ' flipH="1"'
        else:
            horizontal_flip = ""

        if dy < 0:
            vertical_flip: str = ' flipV="1"'
        else:
            vertical_flip = ""

        flips: str = (horizontal_flip) + (vertical_flip)
        xf: str = (
            f'<a:xfrm{flips}><a:off x="{emu(min(x,x+dx))}" y="{emu(min(y,y+dy))}"/><a:ext cx="{emu(abs(dx))}" cy="{emu(abs(dy))}"/></a:xfrm>'
        )
        if e["arrow"]:
            arrow: str = '<a:tailEnd type="triangle" w="sm" len="sm"/>'
        else:
            arrow = ""

        return f'<p:sp>{nv}<p:spPr>{xf}<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="{emu(e["width"])}">{fill(e["color"])}{arrow}</a:ln></p:spPr></p:sp>'

    if kind == "box":
        if e["radius"]:
            geom: str = "roundRect"
        else:
            geom = "rect"

        if e["radius"]:
            adjust: str = '<a:gd name="adj" fmla="val 6500"/>'
        else:
            adjust = ""

        if e["border"]:
            border: str = f"""<a:ln w="12700">{fill(e['border'])}</a:ln>"""
        else:
            border = "<a:ln><a:noFill/></a:ln>"

        return f'<p:sp>{nv}<p:spPr>{xfrm(e)}<a:prstGeom prst="{geom}"><a:avLst>{adjust}</a:avLst></a:prstGeom>{fill(e["fill"])}{border}</p:spPr></p:sp>'

    paragraphs: list[str] = []
    value: str
    for value in e["lines"]:
        ppr: str = (
            f'<a:pPr algn="{dict(left="l",center="ctr",right="r")[e["align"]]}"><a:lnSpc><a:spcPts val="{round(e["size"]*122)}"/></a:lnSpc><a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="0"/></a:spcAft></a:pPr>'
        )
        rpr: str = (
            f'<a:rPr lang="pt-BR" sz="{round(e["size"]*100)}" b="{int(e["bold"])}">{fill(e["color"])}<a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:rPr>'
        )
        paragraphs.append(
            f'<a:p>{ppr}<a:r>{rpr}<a:t xml:space="preserve">{escape(value)}</a:t></a:r><a:endParaRPr lang="pt-BR" sz="{round(e["size"]*100)}"/></a:p>'
        )

    return f'<p:sp>{nv}<p:spPr>{xfrm(e)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"><a:noAutofit/></a:bodyPr><a:lstStyle/>{"".join(paragraphs)}</p:txBody></p:sp>'


def rels(items: list[tuple[str, str, str]]) -> str:
    relationship_elements: list[str] = []
    target: str
    kind: str
    i: str
    for i, kind, target in items:
        relationship_elements.append(
            f'<Relationship Id="{i}" Type="{NS_R}/{kind}" Target="{target}"/>'
        )

    return (
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(relationship_elements)
        + "</Relationships>"
    )


def make_pptx(path: Path) -> None:
    parts: dict[str, str | bytes] = {}
    override: list[str] = []

    def add(name: str, value: str | bytes, content_type: str | None = None) -> None:
        parts[name] = value
        if content_type:
            override.append(
                f'<Override PartName="/{name}" ContentType="{content_type}"/>'
            )

    prefix: str = "application/vnd.openxmlformats-officedocument.presentationml."
    add("_rels/.rels", rels([("rId1", "officeDocument", "ppt/presentation.xml")]))
    slide_identifiers: list[str] = []
    slide_index: int
    for slide_index in range(1, 13):
        slide_identifiers.append(
            f'<p:sldId id="{255 + slide_index}" r:id="rId{slide_index + 1}"/>'
        )

    ids: str = "".join(slide_identifiers)
    add(
        "ppt/presentation.xml",
        f'<p:presentation xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rId14"/></p:notesMasterIdLst><p:sldIdLst>{ids}</p:sldIdLst><p:sldSz cx="{emu(W)}" cy="{emu(H)}" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/><p:defaultTextStyle/></p:presentation>',
        prefix + "presentation.main+xml",
    )
    slide_relationships: list[tuple[str, str, str]] = []
    for slide_index in range(1, 13):
        slide_relationships.append(
            (f"rId{slide_index + 1}", "slide", f"slides/slide{slide_index}.xml")
        )

    add(
        "ppt/_rels/presentation.xml.rels",
        rels(
            [("rId1", "slideMaster", "slideMasters/slideMaster1.xml")]
            + slide_relationships
            + [("rId14", "notesMaster", "notesMasters/notesMaster1.xml")]
        ),
    )
    cmap: str = (
        '<p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" bg1="lt1" bg2="lt2" folHlink="folHlink" hlink="hlink" tx1="dk1" tx2="dk2"/>'
    )
    add(
        "ppt/slideMasters/slideMaster1.xml",
        f'<p:sldMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld><p:spTree>{GROUP}</p:spTree></p:cSld>{cmap}<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>',
        prefix + "slideMaster+xml",
    )
    add(
        "ppt/slideMasters/_rels/slideMaster1.xml.rels",
        rels(
            [
                ("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"),
                ("rId2", "theme", "../theme/theme1.xml"),
            ]
        ),
    )
    add(
        "ppt/slideLayouts/slideLayout1.xml",
        f'<p:sldLayout xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" type="blank" preserve="1"><p:cSld name="Em branco"><p:spTree>{GROUP}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>',
        prefix + "slideLayout+xml",
    )
    add(
        "ppt/slideLayouts/_rels/slideLayout1.xml.rels",
        rels([("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")]),
    )
    colors: dict[str, str] = dict(
        dk1=NAVY,
        lt1=WHITE,
        dk2=MUTED,
        lt2=PAPER,
        accent1=BLUE,
        accent2=SKY,
        accent3=ICE,
        accent4="6B91B0",
        accent5="48799F",
        accent6="BED8EA",
        hlink=BLUE,
        folHlink=BLUE,
    )
    theme_color_elements: list[str] = []
    theme_color: str
    theme_name: str
    for theme_name, theme_color in colors.items():
        theme_color_elements.append(
            f'<a:{theme_name}><a:srgbClr val="{theme_color}"/></a:{theme_name}>'
        )

    colorxml: str = "".join(theme_color_elements)
    theme_font_elements: list[str] = []
    for theme_name in ("major", "minor"):
        theme_font_elements.append(
            f'<a:{theme_name}Font><a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/></a:{theme_name}Font>'
        )

    fontxml: str = "".join(theme_font_elements)
    solid: str = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    theme_line_elements: list[str] = []
    w: int
    for w in (6350, 12700, 19050):
        theme_line_elements.append(
            f'<a:ln w="{w}" cap="flat" cmpd="sng" algn="ctr">{solid}<a:prstDash val="solid"/><a:miter lim="800000"/></a:ln>'
        )

    fmts: str = (
        f"<a:fillStyleLst>{solid*3}</a:fillStyleLst><a:lnStyleLst>"
        + "".join(theme_line_elements)
        + f'</a:lnStyleLst><a:effectStyleLst>{"<a:effectStyle><a:effectLst/></a:effectStyle>"*3}</a:effectStyleLst><a:bgFillStyleLst>{solid*3}</a:bgFillStyleLst>'
    )
    add(
        "ppt/theme/theme1.xml",
        f'<a:theme xmlns:a="{NS_A}" name="UERJ Azul"><a:themeElements><a:clrScheme name="UERJ">{colorxml}</a:clrScheme><a:fontScheme name="Arial">{fontxml}</a:fontScheme><a:fmtScheme name="Simples">{fmts}</a:fmtScheme></a:themeElements></a:theme>',
        "application/vnd.openxmlformats-officedocument.theme+xml",
    )
    add(
        "ppt/notesMasters/notesMaster1.xml",
        f'<p:notesMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld><p:spTree>{GROUP}</p:spTree></p:cSld>{cmap}<p:notesStyle/></p:notesMaster>',
        prefix + "notesMaster+xml",
    )
    add(
        "ppt/notesMasters/_rels/notesMaster1.xml.rels",
        rels([("rId1", "theme", "../theme/theme1.xml")]),
    )
    slide_data: Slide
    for slide_index, slide_data in enumerate(SLIDES, 1):
        shape_elements: list[str] = []
        element: dict[str, Any]
        shape_index: int
        for shape_index, element in enumerate(slide_data["elements"], 2):
            shape_elements.append(shape_xml(element, shape_index))

        xml: str = "".join(shape_elements)
        add(
            f"ppt/slides/slide{slide_index}.xml",
            f'<p:sld xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld name="{escape(slide_data["section"])}"><p:spTree>{GROUP}{xml}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>',
            prefix + "slide+xml",
        )
        add(
            f"ppt/slides/_rels/slide{slide_index}.xml.rels",
            rels(
                [
                    ("rId1", "slideLayout", "../slideLayouts/slideLayout1.xml"),
                    ("rId2", "image", "../media/logouerj.png"),
                    (
                        "rId3",
                        "notesSlide",
                        f"../notesSlides/notesSlide{slide_index}.xml",
                    ),
                ]
            ),
        )
        note_paragraphs: list[str] = []
        note_text: str
        for note_text in slide_data.get("notes", "").splitlines():
            note_paragraphs.append(
                f'<a:p><a:r><a:rPr lang="pt-BR"/><a:t>{escape(note_text)}</a:t></a:r></a:p>'
            )

        noteparas: str = "".join(note_paragraphs)
        noteshape: str = (
            f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notas de fala"/><p:cNvSpPr txBox="1"/><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>{noteparas}</p:txBody></p:sp>'
        )
        add(
            f"ppt/notesSlides/notesSlide{slide_index}.xml",
            f'<p:notes xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld><p:spTree>{GROUP}{noteshape}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>',
            prefix + "notesSlide+xml",
        )
        add(
            f"ppt/notesSlides/_rels/notesSlide{slide_index}.xml.rels",
            rels(
                [
                    ("rId1", "notesMaster", "../notesMasters/notesMaster1.xml"),
                    ("rId2", "slide", f"../slides/slide{slide_index}.xml"),
                ]
            ),
        )

    parts["ppt/media/logouerj.png"] = LOGO.read_bytes()
    parts["[Content_Types].xml"] = (
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
        + "".join(override)
        + "</Types>"
    )
    warn_before_overwrite(path, LOGGER)
    z: ZipFile
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        data: str | bytes
        name: str
        for name, data in parts.items():
            if isinstance(data, str):
                ET.fromstring(data)
                data = (
                    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + data
                ).encode("utf-8")

            z.writestr(name, data)
    # Relações quebradas fazem o PowerPoint solicitar reparo do arquivo.

    import posixpath

    for name, data in parts.items():
        if not name.endswith(".rels"):
            continue

        base: str = posixpath.dirname(posixpath.dirname(name))
        rel: ET.Element[str]
        for rel in ET.fromstring(data):
            target: str = posixpath.normpath(posixpath.join(base, rel.attrib["Target"]))
            assert target in parts, (name, target)


def tex_escape(value: str) -> str:
    mapping: dict[str, str] = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
        "→": r"\ensuremath{\rightarrow}",
    }
    escaped_characters: list[str] = []
    character: str
    for character in value:
        escaped_characters.append(mapping.get(character, character))

    return "".join(escaped_characters)


def make_pdf(path: Path) -> None:
    temp: Path = _compose_slide_latex()
    _compile_slide_pdf(temp, path)
    _render_overview(temp, path)


def _compose_slide_latex() -> Path:
    """Escreve fontes temporárias sem executar programas externos."""
    temp: Path = Path(tempfile.mkdtemp(prefix="tcc-slides-"))
    shutil.copyfile(LOGO, temp / "logouerj.png")
    colors: set[Any] = set()
    slide_data: Slide
    for slide_data in SLIDES:
        element: dict[str, Any]
        for element in slide_data["elements"]:
            attribute_value: Any
            attribute_name: str
            for attribute_name, attribute_value in element.items():
                if attribute_name in ("fill", "color", "border") and attribute_value:
                    colors.add(attribute_value)

    preamble: str = r"""\documentclass{article}
\usepackage[paperwidth=960bp,paperheight=540bp,margin=0bp]{geometry}
\usepackage{fontspec}
\setmainfont{Arial}
\usepackage{tikz}
\usetikzlibrary{arrows.meta}
\usepackage{graphicx}
\pagestyle{empty}
\setlength{\parindent}{0pt}
"""
    color_definitions: list[str] = []
    color_value: str
    for color_value in sorted(colors):
        color_definitions.append(
            f"\\definecolor{{c{color_value}}}{{HTML}}{{{color_value}}}\n"
        )

    preamble += "".join(color_definitions)
    pages: list[str] = []
    for slide_data in SLIDES:
        commands: list[str] = []
        for element in slide_data["elements"]:
            coordinates: list[Any] = []
            for attribute_name in ("x", "y", "w", "h"):
                coordinates.append(element[attribute_name])

            h: float
            w: float
            y: float
            x: float
            x, y, w, h = coordinates
            if element["kind"] == "box":
                if element["border"]:
                    border_color: str = f"c{element['border']}"
                else:
                    border_color = "none"

                opts: str = f'fill=c{element["fill"]},draw=' + (border_color)
                if element["radius"]:
                    opts += f',rounded corners={element["radius"]}bp'

                commands.append(f"\\path[{opts}] ({x},{-y}) rectangle ({x+w},{-y-h});")
            elif element["kind"] == "line":
                opts = f'draw=c{element["color"]},line width={element["width"]}bp'
                if element["arrow"]:
                    opts += ",-{Stealth[length=5bp,width=4bp]}"

                commands.append(f"\\draw[{opts}] ({x},{-y}) -- ({x+w},{-y-h});")
            elif element["kind"] == "image":
                commands.append(
                    f"\\node[anchor=north west,inner sep=0pt] at ({x},{-y}) {{\\includegraphics[width={w}bp,height={h}bp]{{logouerj.png}}}};"
                )
            else:
                if element["bold"]:
                    weight: str = "\\bfseries"
                else:
                    weight = ""

                escaped_paragraphs: list[str] = []
                t: str
                for t in element["lines"]:
                    escaped_paragraphs.append("\\strut " + tex_escape(t))

                contents: str = r"\\".join(escaped_paragraphs)
                commands.append(
                    f'\\node[anchor=north west,inner sep=0pt,outer sep=0pt,text=c{element["color"]},text width={w}bp,align={element["align"]},font=\\fontsize{{{element["size"]}bp}}{{{element["size"]*1.22}bp}}\\selectfont{weight}] at ({x},{-y}) {{{contents}}};'
                )

        pages.append(
            "\\null\n\\begin{tikzpicture}[remember picture,overlay,x=1bp,y=1bp]\n\\begin{scope}[shift={(current page.north west)}]\n"
            + "\n".join(commands)
            + "\n\\end{scope}\n\\end{tikzpicture}\n"
        )

    (temp / "slides.tex").write_text(
        preamble
        + "\\begin{document}\n"
        + "\\newpage\n".join(pages)
        + "\\end{document}\n",
        encoding="utf-8",
    )
    return temp


def _compile_slide_pdf(temp: Path, path: Path) -> None:
    """Executa as duas passagens exigidas pelo posicionamento TikZ."""
    warn_before_overwrite(path, LOGGER)
    # TikZ calcula as coordenadas relativas à página no arquivo auxiliar.
    # A segunda passagem é obrigatória para posicionar os slides corretamente.
    _: Any
    for _ in range(2):
        result: subprocess.CompletedProcess[str] = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "slides.tex"],
            cwd=temp,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode:
            raise RuntimeError(f"XeLaTeX: {temp}\n{result.stdout[-6000:]}")

    shutil.copyfile(temp / "slides.pdf", path)
    print(f"Fontes temporárias e log do PDF: {temp}")
    if "Overfull" in result.stdout or "Missing character" in result.stdout:
        LOGGER.warning("XeLaTeX reportou avisos de composição; confira o log nativo.")

    composition_warnings: list[str] = []
    t: str
    for t in result.stdout.splitlines():
        if "Overfull" in t or "Missing character" in t:
            composition_warnings.append(t)

    print("Avisos de composição:", "\n".join(composition_warnings) or "nenhum")


def _render_overview(temp: Path, path: Path) -> None:
    """Renderiza a visão geral depois que o PDF está concluído."""
    warn_before_overwrite(OUT / "APRESENTACAO_VISAO_GERAL.png", LOGGER)
    # A prévia facilita conferir o conjunto sem abrir os 12 slides individualmente.
    subprocess.run(
        ["pdftoppm", "-scale-to", "1100", "-png", str(path), str(temp / "slide")],
        check=True,
        capture_output=True,
    )
    files: list[Path] = sorted(temp.glob("slide-*.png"))
    assert len(files) == 12, f"Quantidade inesperada de páginas: {len(files)}"
    overview: Image.Image = Image.new("RGB", (1680, 1320), "#dce4ec")
    page_image: Path
    slide_index: int
    for slide_index, page_image in enumerate(files):
        rendered: Image.Image
        with Image.open(page_image) as rendered:
            thumbnail: Image.Image = ImageOps.contain(rendered, (540, 304))
            overview.paste(
                thumbnail, (20 + (slide_index % 3) * 560, 20 + (slide_index // 3) * 330)
            )

    overview.save(OUT / "APRESENTACAO_VISAO_GERAL.png")


def build_parser(description: str | None = __doc__) -> argparse.ArgumentParser:
    """Expõe caminhos opcionais; execução sem argumentos conserva os padrões."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=description)
    parser.add_argument("--source-dir", type=Path, default=ROOT / "anteprojeto")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "anteprojeto")
    parser.add_argument("--font-dir", type=Path, default=Path("C:/Windows/Fonts"))
    return parser


def configure_paths(source_dir: Path, output_dir: Path, font_dir: Path) -> None:
    """Atualiza os caminhos compartilhados pelos geradores, sem alterar arquivos."""
    global SOURCE_DIR, OUT, LOGO, FONT_DIR
    SOURCE_DIR = source_dir
    OUT = output_dir
    LOGO = SOURCE_DIR / "imagens/logouerj.png"
    FONT_DIR = font_dir


def main() -> None:
    parser: argparse.ArgumentParser = build_parser()
    args: argparse.Namespace = parser.parse_args()
    configure_paths(args.source_dir, args.output_dir, args.font_dir)
    OUT.mkdir(parents=True, exist_ok=True)
    protected: list[Path] = [
        SOURCE_DIR / "pre_projeto.tex",
        SOURCE_DIR / "pre_projeto.pdf",
        SOURCE_DIR / "ROTEIRO_APRESENTACAO.md",
        SOURCE_DIR / "REVISAO_COMENTARIOS_THIAGO.md",
    ]
    before: dict[Path, str] = {}
    p: Path
    for p in protected:
        before[p] = hashlib.sha256(p.read_bytes()).hexdigest()

    content()
    notes_from_markdown()
    assert len(SLIDES) == 12
    make_pptx(OUT / f"{STEM}.pptx")
    make_pdf(OUT / f"{STEM}.pdf")
    protected_hashes: dict[Path, str] = {}
    for p in protected:
        protected_hashes[p] = hashlib.sha256(p.read_bytes()).hexdigest()

    assert before == protected_hashes
    LOGGER.info("Apresentação gerada: %s slides.", len(SLIDES))
    print("12 slides gerados; anteprojeto e roteiros preservados.")


if __name__ == "__main__":
    run_logged_script(main, LOGGER)
