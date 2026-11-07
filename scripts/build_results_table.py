"""Agrega relatórios ``metrics.json`` em CSV e em uma tabela LaTeX."""

from __future__ import annotations

from typing import Any

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import argparse
import json
from logging import Logger
from pathlib import Path

import pandas as pd

from tcc_phishing.logging_utils import (
    get_logger,
    run_logged_script,
    warn_before_overwrite,
)

LOGGER: Logger = get_logger("scripts.build_results_table")


COLUMNS: list[str] = [
    "precision_phishing",
    "recall_phishing",
    "f1_phishing",
    "macro_f1",
    "pr_auc",
    "balanced_accuracy",
]


def collect(root: Path) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    path: Path
    for path in sorted(root.rglob("metrics.json")):
        report: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        metrics: dict[str, Any] | None = report.get("metrics")
        if not metrics:
            continue

        selected_metrics: dict[str, Any] = {}
        column: str
        for column in COLUMNS:
            selected_metrics[column] = metrics.get(column)

        rows.append(
            {
                "model": report.get("model", path.parent.name),
                "split": report.get("split", "unknown"),
                "report": str(path),
                **selected_metrics,
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=Path("reports/generated"))
    parser.add_argument(
        "--output", type=Path, default=Path("reports/generated/results_table.csv")
    )
    parser.add_argument(
        "--latex", type=Path, default=Path("reports/generated/results_table.tex")
    )
    args: argparse.Namespace = parser.parse_args()
    table: pd.DataFrame = collect(args.reports)
    if table.empty:
        raise SystemExit(
            f"Nenhum metrics.json com métricas encontrado em {args.reports}"
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.latex.parent.mkdir(parents=True, exist_ok=True)
    warn_before_overwrite(args.output, LOGGER)
    table.to_csv(args.output, index=False)
    display: pd.DataFrame = table.drop(columns=["report"]).copy()
    warn_before_overwrite(args.latex, LOGGER)
    args.latex.write_text(
        display.to_latex(index=False, float_format="%.3f"), encoding="utf-8"
    )
    LOGGER.info("Tabela gerada: %s relatórios agregados.", len(table))
    print(f"Tabela CSV: {args.output}")
    print(f"Tabela LaTeX: {args.latex}")


if __name__ == "__main__":
    run_logged_script(main, LOGGER)
