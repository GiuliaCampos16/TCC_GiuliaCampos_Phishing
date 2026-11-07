"""Cria um PDF de ensaio: miniatura e fala de cada um dos 12 slides.

Executar com Python e XeLaTeX disponíveis. Não altera os slides nem o roteiro.
"""

from __future__ import annotations

from typing import Any, Callable, TYPE_CHECKING

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import argparse
import importlib
import re
import shutil
import subprocess
import tempfile
from logging import Logger
from pathlib import Path

if TYPE_CHECKING:
    from scripts import build_presentation as presentation
else:
    # Execução direta coloca scripts/ no sys.path; import como pacote usa o
    # nome qualificado. A escolha mantém ambos os modos de utilização.
    module_name: str = "build_presentation"
    if __package__:
        module_name = "scripts.build_presentation"

    presentation: Any = importlib.import_module(module_name)

OUT: Path = presentation.OUT
SLIDES: list[presentation.Slide] = presentation.SLIDES
content: Callable[[], None] = presentation.content
tex_escape: Callable[[str], str] = presentation.tex_escape

from tcc_phishing.logging_utils import (
    get_logger,
    run_logged_script,
    warn_before_overwrite,
)

LOGGER: Logger = get_logger("scripts.build_speaker_notes")


def main() -> None:
    parser: argparse.ArgumentParser = presentation.build_parser(description=__doc__)
    args: argparse.Namespace = parser.parse_args()
    presentation.configure_paths(args.source_dir, args.output_dir, args.font_dir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    content()
    source: str = (args.source_dir / "ROTEIRO_APRESENTACAO.md").read_text(
        encoding="utf-8"
    )
    sections: list[str | Any] = re.split(r"^## Slide \d+[^\n]*\n", source, flags=re.M)[
        1:
    ]
    assert len(sections) == len(SLIDES) == 12
    temp: Path = Path(tempfile.mkdtemp(prefix="tcc-falas-"))
    shutil.copyfile(
        args.source_dir / "APRESENTACAO_ANTEPROJETO.pdf", temp / "slides.pdf"
    )
    preamble: str = r"""\documentclass[12pt,a4paper]{article}
\usepackage[margin=18mm]{geometry}
\usepackage{fontspec}
\setmainfont{Arial}
\usepackage{graphicx}
\usepackage{xcolor}
\definecolor{navy}{HTML}{102F49}
\definecolor{blue}{HTML}{246C9B}
\setlength{\parindent}{0pt}
\setlength{\parskip}{7pt}
\renewcommand{\baselinestretch}{1.12}
\pagestyle{plain}
\begin{document}
"""
    pages: list[str] = []
    section: str | Any
    slide: presentation.Slide
    number: int
    for number, (slide, section) in enumerate(zip(SLIDES, sections), 1):
        note: re.Match[str] | None = re.search(
            r"\*\*Notas de fala:\*\*\s*(.*?)(?=\n\*\*Referências|\n---|\n## |\Z)",
            section,
            re.S,
        )
        timing: re.Match[str] | None = re.search(
            r"\*\*Tempo sugerido:\*\*\s*([^\n]+)", section
        )
        assert note and timing, number
        if number == 1:
            heading: str = "Capa"
        else:
            heading = slide["title"]

        escaped_paragraphs: list[str] = []
        p: str | Any
        for p in note.group(1).strip().split("\n\n"):
            escaped_paragraphs.append(tex_escape(p.strip()))

        speech: str = "\n\n".join(escaped_paragraphs)
        pages.append(
            r"{\small\color{blue}\textbf{ROTEIRO DE FALA · SLIDE "
            + f"{number:02d} / 12"
            + r"}\hfill "
            + tex_escape(timing.group(1))
            + "}\n\n"
            + r"{\Large\color{navy}\textbf{"
            + tex_escape(heading)
            + "}}\n\n"
            + r"\begin{center}\fbox{\includegraphics[page="
            + str(number)
            + r",width=150mm]{slides.pdf}}\end{center}"
            + "\n"
            + r"{\color{blue}\textbf{O que falar}}"
            + "\n\n"
            + speech
        )

    (temp / "falas.tex").write_text(
        preamble + "\n\\clearpage\n".join(pages) + "\n\\end{document}\n",
        encoding="utf-8",
    )
    result: subprocess.CompletedProcess[str] = subprocess.run(
        ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "falas.tex"],
        cwd=temp,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode:
        raise RuntimeError(result.stdout[-6000:])

    if "Overfull" in result.stdout or "Missing character" in result.stdout:
        raise RuntimeError("Conferir composição: " + str(temp))

    target: Path = args.output_dir / "FALAS_APRESENTACAO.pdf"
    warn_before_overwrite(target, LOGGER)
    shutil.copyfile(temp / "falas.pdf", target)
    LOGGER.info("Roteiro de falas gerado: %s slides.", len(SLIDES))
    print(target)
    print("Fontes e log:", temp)


if __name__ == "__main__":
    run_logged_script(main, LOGGER)
