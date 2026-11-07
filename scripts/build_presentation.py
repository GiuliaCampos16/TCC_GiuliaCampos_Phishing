"""Gera slides editáveis (OOXML) e PDF, sem alterar o anteprojeto.

Dependências: Pillow (medição de texto) e XeLaTeX (PDF). Os dois formatos
compartilham conteúdo e coordenadas; nenhuma captura de slide entra no PPTX.
Uso: python scripts/build_presentation.py
"""

from __future__ import annotations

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

from tcc_phishing.logging_utils import get_logger, setup_logging


LOGGER: Logger = get_logger("scripts.build_presentation")


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "anteprojeto"
LOGO = OUT / "imagens/logouerj.png"
STEM = "APRESENTACAO_ANTEPROJETO"
W, H = 960, 540
NAVY, BLUE, SKY = "102F49", "246C9B", "A8D7F5"
ICE, PAPER, WHITE = "E5F1FA", "F5F8FC", "FFFFFF"
MUTED, LINE = "536B7E", "D3E2EE"
TITLE = "Detecção de phishing em e-mails em português: uma avaliação de modelos de linguagem"
FONT_DIR = Path("C:/Windows/Fonts")
SLIDES: list[dict] = []


def slide(section: str, title: str | None = None) -> dict:
    s = {"section": section, "title": title or TITLE, "elements": []}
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


def box(s, x, y, w, h, fill=WHITE, border=None, radius=0):
    s["elements"].append(dict(kind="box", x=x, y=y, w=w, h=h,
                              fill=fill, border=border, radius=radius))


def image(s, x, y, w, h):
    s["elements"].append(dict(kind="image", x=x, y=y, w=w, h=h))


def line(s, x1, y1, x2, y2, color=BLUE, arrow=False, width=1.4):
    s["elements"].append(dict(kind="line", x=x1, y=y1, w=x2-x1, h=y2-y1,
                              color=color, arrow=arrow, width=width))


def wrap(value: str, width: float, size: float, bold: bool) -> list[str]:
    font = ImageFont.truetype(str(FONT_DIR / ("arialbd.ttf" if bold else "arial.ttf")), round(size*4))
    result = []
    for paragraph in value.split("\n"):
        current = ""
        for word in paragraph.split():
            candidate = f"{current} {word}".strip()
            if current and font.getlength(candidate)/4 > width-3:
                result.append(current)
                current = word
            else:
                current = candidate
        result.append(current)
    return result


def text(s, x, y, w, value, size=20, color=NAVY, bold=False, align="left"):
    lines = wrap(value, w, size, bold)
    h = len(lines)*size*1.22 + 3
    if x < 0 or x+w > W+0.1 or y < 0 or y+h > H+0.1:
        raise ValueError(f"Texto fora do slide {len(SLIDES)}: {value}")
    s["elements"].append(dict(kind="text", x=x, y=y, w=w, h=h,
                              lines=lines, size=size, color=color, bold=bold, align=align))
    return h


def tag(s, x, y, label, w=190, dark=False):
    box(s, x, y, w, 25, NAVY if dark else ICE, radius=5)
    text(s, x+10, y+5, w-20, label, 10, SKY if dark else BLUE, True)


def card(s, x, y, w, h, label, body, dark=False, size=20):
    box(s, x, y, w, h, NAVY if dark else WHITE, radius=9)
    box(s, x+20, y+22, 28, 3, SKY)
    text(s, x+20, y+41, w-40, label, 20, WHITE if dark else NAVY, True)
    text(s, x+20, y+84, w-40, body, size, ICE if dark else MUTED)


def content():
    s = slide("Capa")
    box(s, 0, 0, 708, H, NAVY)
    box(s, 708, 0, 252, H, WHITE)
    text(s, 46, 36, 615, "UNIVERSIDADE DO ESTADO DO RIO DE JANEIRO", 12, WHITE, True)
    text(s, 46, 60, 600, "Faculdade de Engenharia", 16, SKY)
    box(s, 46, 115, 55, 4, SKY)
    text(s, 46, 149, 610, "Detecção de phishing\nem e-mails em português:", 34, WHITE, True)
    text(s, 46, 245, 610, "uma avaliação de\nmodelos de linguagem", 34, SKY, True)
    text(s, 46, 397, 275, "ALUNA", 10, SKY, True)
    text(s, 46, 420, 275, "Giulia Campos de Souza", 18, WHITE, True)
    text(s, 347, 397, 313, "ORIENTADOR", 10, SKY, True)
    text(s, 347, 420, 313, "Prof. Thiago Medeiros\nCarvalho", 18, WHITE)
    image(s, 750, 125, 168, 168)
    text(s, 735, 390, 198, "Projeto de Graduação A", 15, NAVY, False, "center")
    text(s, 735, 422, 198, "2026/1", 27, BLUE, True, "center")

    s = slide("Motivação", "O desafio não está em uma palavra isolada")
    text(s, 40, 151, 860, "Mensagens verdadeiras e golpes podem usar a mesma linguagem.", 23, MUTED)
    card(s, 40, 215, 430, 182, "Uma entrega urgente", "“Urgente: envie o trabalho pelo portal da disciplina.”", size=22)
    card(s, 490, 215, 430, 182, "Um pedido de dados", "“Urgente: informe sua senha para evitar o bloqueio.”", dark=True, size=22)
    text(s, 55, 410, 850, "Exemplos fictícios: uma frase, sozinha, não comprova fraude ou legitimidade.", 13, MUTED)
    text(s, 40, 451, 870, "Como detectar golpes sem acusar mensagens legítimas?", 24, BLUE, True)

    s = slide("Proposta", "Uma comparação para entender acertos e erros")
    box(s, 40, 151, 880, 112, NAVY, radius=9)
    text(s, 63, 172, 830, "Em que condições modelos de linguagem leves identificam phishing em e-mails em português?", 27, WHITE, True)
    for x, n, title, body in [
        (40, "01", "Preparar a base", "Mensagens com classes conhecidas: legítimo ou phishing."),
        (340, "02", "Comparar abordagens", "Métodos tradicionais, BERTimbau e generativos leves."),
        (640, "03", "Entender os erros", "Golpes não detectados e alertas indevidos.")]:
        box(s, x, 286, 280, 184, WHITE, radius=8)
        text(s, x+18, 303, 240, n, 15, BLUE, True)
        text(s, x+18, 337, 245, title, 20, NAVY, True)
        text(s, x+18, 377, 244, body, 19, MUTED)

    s = slide("Fundamentação", "Três formas de analisar o mesmo texto")
    text(s, 40, 151, 875, "PLN: Processamento de Linguagem Natural — análise automática de textos.", 18, MUTED)
    card(s, 40, 202, 280, 233, "Tradicionais", "Aprendem padrões de palavras.\n\nNaive Bayes\nRegressão Logística\nSVM linear", size=18)
    card(s, 340, 202, 280, 233, "BERTimbau", "Considera palavras em contexto.\n\nModelo pré-treinado em português, ajustado para a classificação.", size=18)
    card(s, 640, 202, 280, 233, "Generativos leves", "LLMs: grandes modelos de linguagem.\n\nRecebem instruções para classificar; versões com pesos abertos.", dark=True, size=18)
    text(s, 40, 454, 875, "Saída comum: legítimo ou phishing", 22, BLUE, True)

    s = slide("Referências", "De onde vem a proposta")
    rows = [
        (155, "2019", "PHISHING-PT", "E-mails em português e comparação de métodos tradicionais. [1]"),
        (246, "2019", "BERT", "Representações de palavras que consideram o contexto. [2]"),
        (337, "2020", "BERTimbau", "Modelos BERT pré-treinados para o português brasileiro. [3]")]
    for y, year, name, desc in rows:
        text(s, 40, y+5, 80, year, 21, BLUE, True)
        text(s, 144, y, 740, name, 22, NAVY, True)
        text(s, 144, y+34, 750, desc, 18, MUTED)
        line(s, 144, y+77, 920, y+77, LINE)
    text(s, 40, 450, 875, "Nosso recorte: base própria, avaliação de modelos e análise dos erros.", 21, BLUE, True)

    s = slide("Arquitetura", "Da mensagem à comparação dos modelos")
    tag(s, 40, 151, "PREPARAÇÃO DA BASE", 208)
    items = [(40, "Coleta"), (268, "Preparação"), (496, "Base em português"), (724, "Divisão")]
    for x, label in items:
        box(s, x, 198, 196, 62, ICE, radius=7)
        text(s, x+9, 217, 178, label, 18, NAVY, True, "center")
    for x in (236, 464, 692):
        line(s, x+3, 229, x+27, 229, BLUE, True)
    line(s, 822, 262, 822, 287, BLUE)
    line(s, 822, 287, 260, 287, BLUE)
    line(s, 260, 287, 260, 316, BLUE, True)
    line(s, 822, 287, 822, 316, BLUE, True)
    box(s, 40, 320, 470, 91, NAVY, radius=8)
    text(s, 61, 337, 428, "Treinamento + validação", 21, WHITE, True)
    text(s, 61, 374, 428, "Preparar e configurar as abordagens", 17, ICE)
    box(s, 610, 320, 310, 91, WHITE, border=LINE, radius=8)
    text(s, 628, 337, 274, "Teste reservado", 21, NAVY, True)
    text(s, 628, 374, 274, "Sem escolher configurações", 17, MUTED)
    line(s, 275, 412, 275, 437, BLUE)
    line(s, 765, 412, 765, 437, BLUE)
    line(s, 275, 437, 765, 437, BLUE)
    line(s, 520, 437, 520, 451, BLUE, True)
    box(s, 278, 454, 484, 31, BLUE, radius=5)
    text(s, 289, 461, 462, "Classificações → métricas e análise dos erros", 15, WHITE, True, "center")

    s = slide("Base de dados", "Duas classes, duas origens")
    tag(s, 40, 150, "BASE PRINCIPAL", 157)
    card(s, 40, 196, 430, 190, "Phishing · Catálogo da RNP", "300 transcrições selecionadas\n297 aproveitadas após a preparação", size=21)
    card(s, 490, 196, 430, 190, "Legítimos · e-mails pessoais", "300 mensagens selecionadas\nRevisão manual e proteção dos dados", size=21)
    text(s, 60, 357, 390, "Coleta dos registros mais recentes aos antigos", 13, MUTED)
    text(s, 510, 357, 390, "Mensagens pessoais não serão publicadas", 13, MUTED)
    box(s, 40, 405, 880, 73, NAVY, radius=8)
    text(s, 62, 421, 280, "597 mensagens", 31, WHITE, True)
    text(s, 395, 431, 497, "297 de phishing + 300 legítimas", 23, SKY, True)

    s = slide("Preparação", "Preparar os dados antes de avaliar")
    steps = [(40, "01", "Português", "Selecionar idioma e texto suficiente."),
             (265, "02", "Privacidade", "Mascarar dados pessoais e conferir."),
             (490, "03", "Repetições", "Remover cópias; agrupar semelhantes."),
             (715, "04", "Separação", "Manter cada grupo em um conjunto.")]
    for x, n, title, body in steps:
        box(s, x, 157, 205, 164, WHITE, radius=8)
        text(s, x+15, 173, 175, n, 16, BLUE, True)
        text(s, x+15, 208, 175, title, 20, NAVY, True)
        text(s, x+15, 246, 175, body, 17, MUTED)
    for x, count, title, desc, dark in [(40, "417", "Treinamento · ~70%", "Aprender padrões", True),
                                       (340, "90", "Validação · ~15%", "Escolher configurações", False),
                                       (640, "90", "Teste · ~15%", "Avaliar ao final", False)]:
        box(s, x, 342, 280, 112, NAVY if dark else ICE, radius=7)
        text(s, x+17, 353, 246, title, 16, SKY if dark else BLUE, True)
        text(s, x+17, 380, 85, count, 36, WHITE if dark else NAVY, True)
        text(s, x+110, 389, 154, desc, 16, WHITE if dark else NAVY)
    text(s, 40, 468, 880, "Evitar cópias entre treino e teste impede uma comparação artificialmente fácil.", 15, MUTED)

    s = slide("Avaliação", "Detectar golpes sem multiplicar falsos alarmes")
    text(s, 40, 154, 870, "As abordagens serão comparadas nas mesmas mensagens de teste.", 21, MUTED)
    metrics = [(40, "Recall", "Dos golpes existentes, quantos foram detectados?"),
               (340, "Precisão", "Dos alertas emitidos, quantos estavam corretos?"),
               (640, "F1", "Uma combinação de recall e precisão.")]
    for x, label, desc in metrics:
        card(s, x, 206, 280, 173, label, desc, dark=x == 640, size=19)
    box(s, 40, 398, 880, 82, ICE, radius=8)
    text(s, 59, 411, 840, "Além dos números: ler os erros e testar outras fontes", 20, NAVY, True)
    text(s, 59, 447, 840, "Previstos: Phishing Pot (golpes) e Ubuntu-BR (legítimos).", 18, MUTED)

    s = slide("Cronograma", "Próximos passos do trabalho")
    tag(s, 40, 151, "PLANEJAMENTO PROVISÓRIO", 230)
    line(s, 61, 228, 899, 228, SKY, width=3)
    periods = [(40, "OUT / 2026", "Anteprojeto", "Apresentação em 23/10 e revisão dos dados."),
               (265, "NOV–DEZ / 2026", "Métodos tradicionais", "Estado da arte, experimentos e protótipo."),
               (490, "JAN–FEV / 2027", "Modelos de linguagem", "BERTimbau, LLMs leves e testes externos."),
               (715, "MAR–ABR / 2027", "Consolidação", "Análise dos erros e redação final.")]
    for x, date, title, desc in periods:
        box(s, x+16, 222, 12, 12, BLUE, radius=6)
        text(s, x, 253, 205, date, 15, BLUE, True)
        text(s, x, 290, 205, title, 20, NAVY, True)
        text(s, x, 351, 205, desc, 18, MUTED)
    box(s, 40, 430, 880, 49, NAVY, radius=7)
    text(s, 56, 441, 848, "Escrita ao longo do projeto · Entrega conforme calendário oficial de 2026/2.", 17, WHITE)

    s = slide("Contribuições", "Uma base preparada; resultados a investigar")
    box(s, 40, 156, 340, 253, NAVY, radius=9)
    text(s, 62, 179, 295, "JÁ REALIZADO", 12, SKY, True)
    text(s, 62, 226, 295, "597", 67, WHITE, True)
    text(s, 62, 310, 295, "mensagens preparadas", 23, WHITE, True)
    text(s, 62, 352, 295, "Coleta, seleção e organização da base.", 18, ICE)
    text(s, 415, 166, 485, "O QUE PRETENDEMOS PRODUZIR", 12, BLUE, True)
    for y, title, desc in [(203, "Comparação controlada", "Evidências sobre os modelos em português."),
                            (278, "Compreensão dos erros", "Quais mensagens confundem cada abordagem."),
                            (353, "Procedimento documentado", "Limitações, avaliação e demonstração local.")]:
        text(s, 415, y, 485, title, 21, NAVY, True)
        text(s, 415, y+32, 485, desc, 17, MUTED)
    text(s, 40, 438, 880, "Ainda não há resultados comparativos de desempenho na base real.", 20, BLUE, True)
    text(s, 40, 471, 880, "Limitação a investigar: as duas classes vêm de origens diferentes.", 14, MUTED)

    s = slide("Bibliografia", "Referências e fontes de dados")
    refs = [
        (154, "[1] Scaravelli et al. (2019)", "PHISHING-PT: base em português e filtragem de phishing."),
        (225, "[2] Devlin et al. (2019)", "BERT: Pre-training of Deep Bidirectional Transformers."),
        (296, "[3] Souza, Nogueira e Lotufo (2020)", "BERTimbau: Pretrained BERT Models for Brazilian Portuguese."),
        (367, "[4] Chiew, Yong e Tan (2018)", "A survey of phishing attacks: Their types, vectors and technical approaches.")]
    for y, author, title in refs:
        text(s, 40, y, 565, author, 19, NAVY, True)
        text(s, 40, y+29, 565, title, 15, MUTED)
    box(s, 635, 155, 285, 270, ICE, radius=9)
    text(s, 655, 177, 245, "Fontes das mensagens", 19, NAVY, True)
    text(s, 655, 224, 245, "Base principal\nCatálogo de Fraudes da RNP\nE-mails pessoais revisados", 17, MUTED)
    text(s, 655, 320, 245, "Testes externos previstos\nPhishing Pot\nLista Ubuntu-BR", 17, MUTED)
    text(s, 40, 450, 880, "Obrigada!", 25, BLUE, True)


def notes_from_markdown():
    source = (OUT / "ROTEIRO_APRESENTACAO.md").read_text(encoding="utf-8")
    sections = re.split(r"^## Slide \d+[^\n]*\n", source, flags=re.M)[1:]
    for s, section in zip(SLIDES, sections):
        match = re.search(r"\*\*Notas de fala:\*\*\s*(.*?)(?=\n\*\*Referências|\n---|\n## |\Z)", section, re.S)
        s["notes"] = match.group(1).strip() if match else ""
    SLIDES[0]["notes"] += "\nA capa identifica o semestre 2026/1, conforme solicitado."
    SLIDES[-1]["notes"] += "\n\n" + source.split("## Referências para montagem e consulta")[-1]


# OOXML: formas e textos nativos, não imagens de slides.
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
EMU = 12700


def emu(n):
    return str(round(n*EMU))


def fill(color):
    return f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'


GROUP = '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'


def xfrm(e):
    return f'<a:xfrm><a:off x="{emu(e["x"])}" y="{emu(e["y"])}"/><a:ext cx="{emu(e["w"])}" cy="{emu(e["h"])}"/></a:xfrm>'


def shape_xml(e, idx):
    kind = e["kind"]
    nv = f'<p:nvSpPr><p:cNvPr id="{idx}" name="{kind} {idx}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
    if kind == "image":
        return f'<p:pic><p:nvPicPr><p:cNvPr id="{idx}" name="Logo oficial UERJ" descr="Logo da Universidade do Estado do Rio de Janeiro"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="rId2"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{xfrm(e)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
    if kind == "line":
        # Shape coordinates may run leftwards; OOXML extents must stay nonnegative.
        x, y, dx, dy = e["x"], e["y"], e["w"], e["h"]
        flips = (' flipH="1"' if dx < 0 else '') + (' flipV="1"' if dy < 0 else '')
        xf = f'<a:xfrm{flips}><a:off x="{emu(min(x,x+dx))}" y="{emu(min(y,y+dy))}"/><a:ext cx="{emu(abs(dx))}" cy="{emu(abs(dy))}"/></a:xfrm>'
        arrow = '<a:tailEnd type="triangle" w="sm" len="sm"/>' if e["arrow"] else ''
        return f'<p:sp>{nv}<p:spPr>{xf}<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="{emu(e["width"])}">{fill(e["color"])}{arrow}</a:ln></p:spPr></p:sp>'
    if kind == "box":
        geom = "roundRect" if e["radius"] else "rect"
        adjust = '<a:gd name="adj" fmla="val 6500"/>' if e["radius"] else ''
        border = f'<a:ln w="12700">{fill(e["border"])}</a:ln>' if e["border"] else '<a:ln><a:noFill/></a:ln>'
        return f'<p:sp>{nv}<p:spPr>{xfrm(e)}<a:prstGeom prst="{geom}"><a:avLst>{adjust}</a:avLst></a:prstGeom>{fill(e["fill"])}{border}</p:spPr></p:sp>'
    paragraphs = []
    for value in e["lines"]:
        ppr = f'<a:pPr algn="{dict(left="l",center="ctr",right="r")[e["align"]]}"><a:lnSpc><a:spcPts val="{round(e["size"]*122)}"/></a:lnSpc><a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="0"/></a:spcAft></a:pPr>'
        rpr = f'<a:rPr lang="pt-BR" sz="{round(e["size"]*100)}" b="{int(e["bold"])}">{fill(e["color"])}<a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:rPr>'
        paragraphs.append(f'<a:p>{ppr}<a:r>{rpr}<a:t xml:space="preserve">{escape(value)}</a:t></a:r><a:endParaRPr lang="pt-BR" sz="{round(e["size"]*100)}"/></a:p>')
    return f'<p:sp>{nv}<p:spPr>{xfrm(e)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"><a:noAutofit/></a:bodyPr><a:lstStyle/>{"".join(paragraphs)}</p:txBody></p:sp>'


def rels(items):
    return '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(f'<Relationship Id="{i}" Type="{NS_R}/{kind}" Target="{target}"/>' for i, kind, target in items) + '</Relationships>'


def make_pptx(path):
    parts = {}
    override = []

    def add(name, value, content_type=None):
        parts[name] = value
        if content_type:
            override.append(f'<Override PartName="/{name}" ContentType="{content_type}"/>')

    prefix = "application/vnd.openxmlformats-officedocument.presentationml."
    add("_rels/.rels", rels([("rId1", "officeDocument", "ppt/presentation.xml")]))
    ids = ''.join(f'<p:sldId id="{255+i}" r:id="rId{i+1}"/>' for i in range(1,13))
    add("ppt/presentation.xml", f'<p:presentation xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rId14"/></p:notesMasterIdLst><p:sldIdLst>{ids}</p:sldIdLst><p:sldSz cx="{emu(W)}" cy="{emu(H)}" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/><p:defaultTextStyle/></p:presentation>', prefix+"presentation.main+xml")
    add("ppt/_rels/presentation.xml.rels", rels([("rId1","slideMaster","slideMasters/slideMaster1.xml")] + [(f"rId{i+1}","slide",f"slides/slide{i}.xml") for i in range(1,13)] + [("rId14","notesMaster","notesMasters/notesMaster1.xml")]))
    cmap = '<p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" bg1="lt1" bg2="lt2" folHlink="folHlink" hlink="hlink" tx1="dk1" tx2="dk2"/>'
    add("ppt/slideMasters/slideMaster1.xml", f'<p:sldMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld><p:spTree>{GROUP}</p:spTree></p:cSld>{cmap}<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>', prefix+"slideMaster+xml")
    add("ppt/slideMasters/_rels/slideMaster1.xml.rels", rels([("rId1","slideLayout","../slideLayouts/slideLayout1.xml"),("rId2","theme","../theme/theme1.xml")]))
    add("ppt/slideLayouts/slideLayout1.xml", f'<p:sldLayout xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" type="blank" preserve="1"><p:cSld name="Em branco"><p:spTree>{GROUP}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>', prefix+"slideLayout+xml")
    add("ppt/slideLayouts/_rels/slideLayout1.xml.rels", rels([("rId1","slideMaster","../slideMasters/slideMaster1.xml")]))
    colors = dict(dk1=NAVY,lt1=WHITE,dk2=MUTED,lt2=PAPER,accent1=BLUE,accent2=SKY,accent3=ICE,accent4="6B91B0",accent5="48799F",accent6="BED8EA",hlink=BLUE,folHlink=BLUE)
    colorxml = ''.join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k,v in colors.items())
    fontxml = ''.join(f'<a:{k}Font><a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/></a:{k}Font>' for k in ("major","minor"))
    solid = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    fmts = f'<a:fillStyleLst>{solid*3}</a:fillStyleLst><a:lnStyleLst>' + ''.join(f'<a:ln w="{w}" cap="flat" cmpd="sng" algn="ctr">{solid}<a:prstDash val="solid"/><a:miter lim="800000"/></a:ln>' for w in (6350,12700,19050)) + f'</a:lnStyleLst><a:effectStyleLst>{"<a:effectStyle><a:effectLst/></a:effectStyle>"*3}</a:effectStyleLst><a:bgFillStyleLst>{solid*3}</a:bgFillStyleLst>'
    add("ppt/theme/theme1.xml", f'<a:theme xmlns:a="{NS_A}" name="UERJ Azul"><a:themeElements><a:clrScheme name="UERJ">{colorxml}</a:clrScheme><a:fontScheme name="Arial">{fontxml}</a:fontScheme><a:fmtScheme name="Simples">{fmts}</a:fmtScheme></a:themeElements></a:theme>', "application/vnd.openxmlformats-officedocument.theme+xml")
    add("ppt/notesMasters/notesMaster1.xml", f'<p:notesMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld><p:spTree>{GROUP}</p:spTree></p:cSld>{cmap}<p:notesStyle/></p:notesMaster>', prefix+"notesMaster+xml")
    add("ppt/notesMasters/_rels/notesMaster1.xml.rels", rels([("rId1","theme","../theme/theme1.xml")]))
    for i,s in enumerate(SLIDES,1):
        xml = ''.join(shape_xml(e,j) for j,e in enumerate(s["elements"],2))
        add(f"ppt/slides/slide{i}.xml", f'<p:sld xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld name="{escape(s["section"])}"><p:spTree>{GROUP}{xml}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>', prefix+"slide+xml")
        add(f"ppt/slides/_rels/slide{i}.xml.rels", rels([("rId1","slideLayout","../slideLayouts/slideLayout1.xml"),("rId2","image","../media/logouerj.png"),("rId3","notesSlide",f"../notesSlides/notesSlide{i}.xml")]))
        noteparas = ''.join(f'<a:p><a:r><a:rPr lang="pt-BR"/><a:t>{escape(p)}</a:t></a:r></a:p>' for p in s.get("notes", "").splitlines())
        noteshape = f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notas de fala"/><p:cNvSpPr txBox="1"/><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>{noteparas}</p:txBody></p:sp>'
        add(f"ppt/notesSlides/notesSlide{i}.xml", f'<p:notes xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld><p:spTree>{GROUP}{noteshape}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>', prefix+"notesSlide+xml")
        add(f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels", rels([("rId1","notesMaster","../notesMasters/notesMaster1.xml"),("rId2","slide",f"../slides/slide{i}.xml")]))
    parts["ppt/media/logouerj.png"] = LOGO.read_bytes()
    parts["[Content_Types].xml"] = '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>' + ''.join(override) + '</Types>'
    with ZipFile(path,"w",ZIP_DEFLATED) as z:
        for name,data in parts.items():
            if isinstance(data,str):
                ET.fromstring(data)
                data = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'+data).encode("utf-8")
            z.writestr(name,data)
    # Check every internal relationship: broken targets cause PowerPoint repair prompts.
    import posixpath
    for name,data in parts.items():
        if not name.endswith(".rels"):
            continue
        base = posixpath.dirname(posixpath.dirname(name))
        for rel in ET.fromstring(data):
            target = posixpath.normpath(posixpath.join(base,rel.attrib["Target"]))
            assert target in parts, (name,target)


def tex_escape(value):
    mapping = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "→": r"\ensuremath{\rightarrow}"}
    return ''.join(mapping.get(c,c) for c in value)


def make_pdf(path):
    temp = Path(tempfile.mkdtemp(prefix="tcc-slides-"))
    shutil.copyfile(LOGO,temp/"logouerj.png")
    colors = {v for s in SLIDES for e in s["elements"] for k,v in e.items() if k in ("fill","color","border") and v}
    preamble = r"""\documentclass{article}
\usepackage[paperwidth=960bp,paperheight=540bp,margin=0bp]{geometry}
\usepackage{fontspec}
\setmainfont{Arial}
\usepackage{tikz}
\usetikzlibrary{arrows.meta}
\usepackage{graphicx}
\pagestyle{empty}
\setlength{\parindent}{0pt}
"""
    preamble += ''.join(f'\\definecolor{{c{c}}}{{HTML}}{{{c}}}\n' for c in sorted(colors))
    pages = []
    for s in SLIDES:
        commands = []
        for e in s["elements"]:
            x,y,w,h = [e[k] for k in ("x","y","w","h")]
            if e["kind"] == "box":
                opts = f'fill=c{e["fill"]},draw=' + (f'c{e["border"]}' if e["border"] else 'none')
                if e["radius"]:
                    opts += f',rounded corners={e["radius"]}bp'
                commands.append(f'\\path[{opts}] ({x},{-y}) rectangle ({x+w},{-y-h});')
            elif e["kind"] == "line":
                opts = f'draw=c{e["color"]},line width={e["width"]}bp'
                if e["arrow"]:
                    opts += ',-{Stealth[length=5bp,width=4bp]}'
                commands.append(f'\\draw[{opts}] ({x},{-y}) -- ({x+w},{-y-h});')
            elif e["kind"] == "image":
                commands.append(f'\\node[anchor=north west,inner sep=0pt] at ({x},{-y}) {{\\includegraphics[width={w}bp,height={h}bp]{{logouerj.png}}}};')
            else:
                weight = r'\bfseries' if e["bold"] else ''
                contents = r'\\'.join(r'\strut '+tex_escape(t) for t in e["lines"])
                commands.append(f'\\node[anchor=north west,inner sep=0pt,outer sep=0pt,text=c{e["color"]},text width={w}bp,align={e["align"]},font=\\fontsize{{{e["size"]}bp}}{{{e["size"]*1.22}bp}}\\selectfont{weight}] at ({x},{-y}) {{{contents}}};')
        pages.append('\\null\n\\begin{tikzpicture}[remember picture,overlay,x=1bp,y=1bp]\n\\begin{scope}[shift={(current page.north west)}]\n' + '\n'.join(commands) + '\n\\end{scope}\n\\end{tikzpicture}\n')
    (temp/"slides.tex").write_text(preamble+'\\begin{document}\n'+ '\\newpage\n'.join(pages)+'\\end{document}\n',encoding="utf-8")
    # TikZ calcula as coordenadas relativas à página no arquivo auxiliar.
    # A segunda passagem é obrigatória para posicionar os slides corretamente.
    for _ in range(2):
        result = subprocess.run(["xelatex","-interaction=nonstopmode","-halt-on-error","slides.tex"],cwd=temp,capture_output=True,text=True,encoding="utf-8",errors="replace")
        if result.returncode:
            raise RuntimeError(f"XeLaTeX: {temp}\n{result.stdout[-6000:]}")
    shutil.copyfile(temp/"slides.pdf",path)
    print(f"Fontes temporárias e log do PDF: {temp}")
    if "Overfull" in result.stdout or "Missing character" in result.stdout:
        LOGGER.warning("XeLaTeX reportou avisos de composição; confira o log nativo.")
    print("Avisos de composição:", '\n'.join(t for t in result.stdout.splitlines() if "Overfull" in t or "Missing character" in t) or "nenhum")
    # A prévia facilita conferir o conjunto sem abrir os 12 slides individualmente.
    subprocess.run(["pdftoppm", "-scale-to", "1100", "-png", str(path),
                    str(temp / "slide")], check=True, capture_output=True)
    files = sorted(temp.glob("slide-*.png"))
    assert len(files) == 12, f"Quantidade inesperada de páginas: {len(files)}"
    sheet = Image.new("RGB", (1680, 1320), "#dce4ec")
    for i, file in enumerate(files):
        with Image.open(file) as rendered:
            thumb = ImageOps.contain(rendered, (540, 304))
            sheet.paste(thumb, (20+(i % 3)*560, 20+(i // 3)*330))
    sheet.save(OUT / "APRESENTACAO_VISAO_GERAL.png")


def main():
    protected = [OUT/"pre_projeto.tex",OUT/"pre_projeto.pdf",OUT/"ROTEIRO_APRESENTACAO.md",OUT/"REVISAO_COMENTARIOS_THIAGO.md"]
    before = {p:hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    content()
    notes_from_markdown()
    assert len(SLIDES) == 12
    make_pptx(OUT/f"{STEM}.pptx")
    make_pdf(OUT/f"{STEM}.pdf")
    assert before == {p:hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    LOGGER.info("Apresentação gerada: %s slides.", len(SLIDES))
    print("12 slides gerados; anteprojeto e roteiros preservados.")


if __name__ == "__main__":
    setup_logging()
    LOGGER.info("Iniciando script build_presentation.")

    error: BaseException
    try:
        main()
    except KeyboardInterrupt:
        LOGGER.warning("Script interrompido pelo usuário.")
        raise
    except SystemExit as error:
        if error.code:
            LOGGER.error("Script encerrado por validação.")
        raise
    except Exception as error:
        LOGGER.error("Falha no script (%s).", type(error).__name__)
        raise
    else:
        LOGGER.info("Script build_presentation concluído.")
