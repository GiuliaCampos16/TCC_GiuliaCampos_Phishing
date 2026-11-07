"""Cria um PDF de ensaio: miniatura e fala de cada um dos 12 slides.

Executar com Python e XeLaTeX disponíveis. Não altera os slides nem o roteiro.
"""

import re
import shutil
import subprocess
import tempfile
from logging import Logger
from pathlib import Path

from build_presentation import OUT, SLIDES, content, tex_escape

from tcc_phishing.logging_utils import get_logger, setup_logging


LOGGER: Logger = get_logger("scripts.build_speaker_notes")


def main():
    content()
    source = (OUT / "ROTEIRO_APRESENTACAO.md").read_text(encoding="utf-8")
    sections = re.split(r"^## Slide \d+[^\n]*\n", source, flags=re.M)[1:]
    assert len(sections) == len(SLIDES) == 12
    temp = Path(tempfile.mkdtemp(prefix="tcc-falas-"))
    shutil.copyfile(OUT / "APRESENTACAO_ANTEPROJETO.pdf", temp / "slides.pdf")
    preamble = r"""\documentclass[12pt,a4paper]{article}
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
    pages = []
    for number, (slide, section) in enumerate(zip(SLIDES, sections), 1):
        note = re.search(r"\*\*Notas de fala:\*\*\s*(.*?)(?=\n\*\*Referências|\n---|\n## |\Z)", section, re.S)
        timing = re.search(r"\*\*Tempo sugerido:\*\*\s*([^\n]+)", section)
        assert note and timing, number
        heading = "Capa" if number == 1 else slide["title"]
        speech = "\n\n".join(tex_escape(p.strip()) for p in note.group(1).strip().split("\n\n"))
        pages.append(
            r"{\small\color{blue}\textbf{ROTEIRO DE FALA · SLIDE " + f"{number:02d} / 12" + r"}\hfill " + tex_escape(timing.group(1)) + "}\n\n"
            + r"{\Large\color{navy}\textbf{" + tex_escape(heading) + "}}\n\n"
            + r"\begin{center}\fbox{\includegraphics[page=" + str(number) + r",width=150mm]{slides.pdf}}\end{center}" + "\n"
            + r"{\color{blue}\textbf{O que falar}}" + "\n\n" + speech
        )
    (temp / "falas.tex").write_text(preamble + "\n\\clearpage\n".join(pages) + "\n\\end{document}\n", encoding="utf-8")
    result = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "falas.tex"], cwd=temp, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stdout[-6000:])
    if "Overfull" in result.stdout or "Missing character" in result.stdout:
        raise RuntimeError("Conferir composição: " + str(temp))
    target = OUT / "FALAS_APRESENTACAO.pdf"
    shutil.copyfile(temp / "falas.pdf", target)
    LOGGER.info("Roteiro de falas gerado: %s slides.", len(SLIDES))
    print(target)
    print("Fontes e log:", temp)


if __name__ == "__main__":
    setup_logging()
    LOGGER.info("Iniciando script build_speaker_notes.")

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
        LOGGER.info("Script build_speaker_notes concluído.")
