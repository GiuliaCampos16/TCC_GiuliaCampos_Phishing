"""Agrega relatórios ``metrics.json`` em CSV e em uma tabela LaTeX."""

from __future__ import annotations

import argparse
import json
from logging import Logger
from pathlib import Path

import pandas as pd

from tcc_phishing.logging_utils import get_logger, setup_logging


LOGGER: Logger = get_logger("scripts.build_results_table")


COLUMNS = [
    "precision_phishing",
    "recall_phishing",
    "f1_phishing",
    "macro_f1",
    "pr_auc",
    "balanced_accuracy",
]


def collect(root: Path) -> pd.DataFrame:
    rows = []
    for path in sorted(root.rglob("metrics.json")):
        report = json.loads(path.read_text(encoding="utf-8"))
        metrics = report.get("metrics")
        if not metrics:
            continue
        rows.append(
            {
                "model": report.get("model", path.parent.name),
                "split": report.get("split", "unknown"),
                "report": str(path),
                **{column: metrics.get(column) for column in COLUMNS},
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=Path("reports/generated"))
    parser.add_argument("--output", type=Path, default=Path("reports/generated/results_table.csv"))
    parser.add_argument("--latex", type=Path, default=Path("reports/generated/results_table.tex"))
    args = parser.parse_args()
    table = collect(args.reports)
    if table.empty:
        raise SystemExit(f"Nenhum metrics.json com métricas encontrado em {args.reports}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.latex.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output, index=False)
    display = table.drop(columns=["report"]).copy()
    args.latex.write_text(display.to_latex(index=False, float_format="%.3f"), encoding="utf-8")
    LOGGER.info("Tabela gerada: %s relatórios agregados.", len(table))
    print(f"Tabela CSV: {args.output}")
    print(f"Tabela LaTeX: {args.latex}")


if __name__ == "__main__":
    setup_logging()
    LOGGER.info("Iniciando script build_results_table.")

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
        LOGGER.info("Script build_results_table concluído.")
