"""Métricas, incerteza estatística e análise de erros."""

from __future__ import annotations

from typing import Any, cast

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import json
from logging import Logger
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from .models import load_artifact, predict_frame

from .logging_utils import get_logger, warn_before_overwrite

LOGGER: Logger = get_logger(__name__)


def metric_summary(
    y_true: np.ndarray, y_pred: np.ndarray, probabilities: np.ndarray
) -> dict[str, float | list]:
    pr_auc: float = float("nan")
    if len(np.unique(y_true)) > 1:
        pr_auc = float(average_precision_score(y_true, probabilities))

    return {
        "precision_phishing": float(
            precision_score(y_true, y_pred, pos_label=1, zero_division=0)
        ),
        "recall_phishing": float(
            recall_score(y_true, y_pred, pos_label=1, zero_division=0)
        ),
        "f1_phishing": float(f1_score(y_true, y_pred, pos_label=1, zero_division=0)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "pr_auc": pr_auc,
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist(),
    }


def external_source_summary(predictions: pd.DataFrame) -> dict[str, dict]:
    """Resume cada fonte externa sem esconder que elas medem tarefas distintas.

    Uma fonte apenas de phishing (por exemplo, RNP) permite estimar recall, mas
    não precisão. Uma fonte apenas legítima (por exemplo, Debian) permite medir
    a taxa de falsos positivos. Métricas binárias completas só são calculadas
    quando a própria fonte contém as duas classes.
    """

    summaries: dict[str, dict] = {}
    group: pd.DataFrame
    source: Any
    for source, group in predictions.groupby("source", dropna=False):
        name: str = str(source)
        labels: np.ndarray = group["label"].astype(int).to_numpy()
        predicted: np.ndarray = group["prediction"].astype(int).to_numpy()
        probabilities: np.ndarray = (
            group["probability_phishing"].astype(float).to_numpy()
        )
        unique: set[Any] = set(labels.tolist())
        if unique == {1}:
            detected: int = int((predicted == 1).sum())
            summaries[name] = {
                "evaluation_type": "phishing_only",
                "rows": len(group),
                "detected_phishing": detected,
                "recall_phishing": detected / len(group),
            }
        elif unique == {0}:
            false_positives: int = int((predicted == 1).sum())
            summaries[name] = {
                "evaluation_type": "legitimate_only",
                "rows": len(group),
                "false_positives": false_positives,
                "false_positive_rate": false_positives / len(group),
                "specificity": 1.0 - (false_positives / len(group)),
            }
        else:
            summaries[name] = {
                "evaluation_type": "mixed_classes",
                "rows": len(group),
                "metrics": metric_summary(labels, predicted, probabilities),
            }

    return summaries


def bootstrap_intervals(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    probabilities: np.ndarray,
    repetitions: int = 1_000,
    seed: int = 42,
) -> dict[str, dict[str, float]]:
    """Bootstrap estratificado por classe com intervalo percentil de 95%."""

    rng: np.random.Generator = np.random.default_rng(seed)
    class_indices: dict[Any, np.ndarray] = {}
    label: Any
    for label in np.unique(y_true):
        class_indices[label] = np.flatnonzero(y_true == label)

    values: dict[str, list[float]] = {}
    key: str
    for key in (
        "precision_phishing",
        "recall_phishing",
        "f1_phishing",
        "macro_f1",
        "pr_auc",
        "balanced_accuracy",
    ):
        values[key] = []

    LOGGER.debug("Bootstrap estratificado: %s repetições; seed=%s.", repetitions, seed)
    _: Any
    for _ in range(repetitions):
        class_samples: list[np.ndarray] = []
        indices: np.ndarray
        for indices in class_indices.values():
            class_samples.append(rng.choice(indices, size=len(indices), replace=True))

        sampled: np.ndarray = np.concatenate(class_samples)
        summary: dict[str, float | list[Any]] = metric_summary(
            y_true[sampled], y_pred[sampled], probabilities[sampled]
        )
        for key in values:
            value: float = float(cast(float, summary[key]))
            if np.isfinite(value):
                values[key].append(value)

    intervals: dict[str, dict[str, float]] = {}
    items: list[float]
    for key, items in values.items():
        if items:
            intervals[key] = {
                "lower": float(np.percentile(items, 2.5)),
                "upper": float(np.percentile(items, 97.5)),
            }

    return intervals


def make_stress_subset(
    frame: pd.DataFrame, phishing_rate: float = 0.13, seed: int = 42
) -> pd.DataFrame:
    """Cria uma visão de teste com prevalência de phishing definida."""

    phishing: Any = frame[frame["label"] == 1]
    legitimate: Any = frame[frame["label"] == 0]
    if phishing.empty or legitimate.empty:
        return frame.iloc[0:0].copy()

    max_total_by_phishing: int = int(len(phishing) / phishing_rate)
    max_total_by_legitimate: int = int(len(legitimate) / (1.0 - phishing_rate))
    total: int = max(1, min(max_total_by_phishing, max_total_by_legitimate))
    phishing_count: int = max(1, round(total * phishing_rate))
    legitimate_count: int = min(len(legitimate), total - phishing_count)
    return pd.concat(
        [
            phishing.sample(n=min(phishing_count, len(phishing)), random_state=seed),
            legitimate.sample(n=legitimate_count, random_state=seed),
        ]
    ).sample(frac=1.0, random_state=seed)


def make_balanced_subset(frame: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    """Amostra a mesma quantidade de legítimos e phishings sem reposição."""

    phishing: Any = frame[frame["label"] == 1]
    legitimate: Any = frame[frame["label"] == 0]
    size: int = min(len(phishing), len(legitimate))
    if size == 0:
        return frame.iloc[0:0].copy()

    return pd.concat(
        [
            phishing.sample(n=size, random_state=seed),
            legitimate.sample(n=size, random_state=seed),
        ]
    ).sample(frac=1.0, random_state=seed)


def _metrics_for_frame(frame: pd.DataFrame) -> dict[str, float | list]:
    return metric_summary(
        frame["label"].astype(int).to_numpy(),
        frame["prediction"].astype(int).to_numpy(),
        frame["probability_phishing"].astype(float).to_numpy(),
    )


def write_confusion_csv(metrics: dict, path: str | Path) -> None:
    matrix: list[list[int]] | None = metrics.get("confusion_matrix")
    if matrix is None:
        return

    warn_before_overwrite(path, LOGGER)
    pd.DataFrame(
        matrix,
        index=["real_legitimo", "real_phishing"],
        columns=["previsto_legitimo", "previsto_phishing"],
    ).to_csv(path)


def evaluate_model(
    data_path: str | Path,
    model_path: str | Path,
    output_directory: str | Path,
    split: str = "test",
    bootstrap_repetitions: int = 1_000,
    seed: int = 42,
) -> dict:
    LOGGER.info("Iniciando avaliação do split %s.", split)
    frame: pd.DataFrame = pd.read_csv(data_path)
    evaluation_frame: pd.DataFrame = frame[frame["split"] == split].copy()
    if evaluation_frame.empty:
        raise ValueError(f"O conjunto '{split}' está vazio.")

    artifact: dict[str, Any] = load_artifact(model_path)
    predictions: pd.DataFrame = predict_frame(artifact, evaluation_frame)
    probabilities: np.ndarray
    y_pred: np.ndarray
    y_true: np.ndarray
    y_true, y_pred, probabilities = prediction_vectors(predictions)
    report: dict = {
        "model": artifact["name"],
        "split": split,
        "rows": len(predictions),
    }
    if split == "external":
        report["external_by_source"] = external_source_summary(predictions)
        if len(np.unique(y_true)) > 1:
            report["combined_metrics_exploratory"] = metric_summary(
                y_true, y_pred, probabilities
            )

        report["note"] = (
            "As fontes externas são reportadas separadamente. A combinação, quando disponível, "
            "é apenas exploratória porque fonte e classe podem estar confundidas."
        )
    else:
        report["metrics"] = metric_summary(y_true, y_pred, probabilities)
        report["confidence_intervals_95"] = bootstrap_intervals(
            y_true, y_pred, probabilities, repetitions=bootstrap_repetitions, seed=seed
        )

    output: Path = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    write_prediction_csvs(predictions, output)

    if split == "test":
        balanced: pd.DataFrame = make_balanced_subset(predictions, seed=seed)
        if not balanced.empty:
            report["balanced_view"] = _metrics_for_frame(balanced)

        stress: pd.DataFrame = make_stress_subset(
            predictions, phishing_rate=0.13, seed=seed
        )
        if not stress.empty:
            report["stress_13_percent"] = _metrics_for_frame(stress)

        write_confusion_csv(report["metrics"], output / "confusion_matrix.csv")

    write_metrics_json(report, output)
    LOGGER.info(
        "Avaliação concluída: %s mensagens; relatórios em %s.", len(predictions), output
    )
    return report


def mcnemar_exact(
    first_predictions: str | Path, second_predictions: str | Path
) -> dict[str, float | int]:
    """Teste exato de McNemar sobre os mesmos IDs de mensagens."""

    LOGGER.info("Iniciando comparação pareada de predições.")
    first: pd.DataFrame = cast(
        pd.DataFrame,
        pd.read_csv(first_predictions)[["record_id", "label", "prediction"]],
    )
    second: pd.DataFrame = cast(
        pd.DataFrame, pd.read_csv(second_predictions)[["record_id", "prediction"]]
    )
    merged: pd.DataFrame = first.merge(
        second, on="record_id", suffixes=("_first", "_second"), validate="one_to_one"
    )
    first_correct: pd.Series = merged["prediction_first"] == merged["label"]
    second_correct: pd.Series = merged["prediction_second"] == merged["label"]
    first_only: int = int((first_correct & ~second_correct).sum())
    second_only: int = int((~first_correct & second_correct).sum())
    discordant: int = first_only + second_only
    p_value: float = 1.0
    if discordant:
        p_value = float(binomtest(min(first_only, second_only), discordant, 0.5).pvalue)

    LOGGER.info(
        "Comparação concluída: %s pares; %s discordantes.", len(merged), discordant
    )
    return {
        "n": len(merged),
        "first_correct_second_wrong": first_only,
        "first_wrong_second_correct": second_only,
        "discordant": discordant,
        "p_value_two_sided": p_value,
    }


def prediction_vectors(
    predictions: pd.DataFrame,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Converte as colunas compartilhadas sem alterar dtype nem ordenação."""
    return (
        predictions["label"].astype(int).to_numpy(),
        predictions["prediction"].astype(int).to_numpy(),
        predictions["probability_phishing"].astype(float).to_numpy(),
    )


def write_prediction_csvs(predictions: pd.DataFrame, output: Path) -> None:
    """Grava as mesmas colunas, incluindo textos privados presentes no corpus."""
    warn_before_overwrite(output / "predictions.csv", LOGGER)
    warn_before_overwrite(output / "errors.csv", LOGGER)
    predictions.to_csv(output / "predictions.csv", index=False)
    predictions[predictions["label"] != predictions["prediction"]].to_csv(
        output / "errors.csv", index=False
    )


def write_metrics_json(report: dict[str, Any], output: Path) -> None:
    """Mantém a serialização JSON anterior, inclusive NaN nas métricas indefinidas."""
    warn_before_overwrite(output / "metrics.json", LOGGER)
    (output / "metrics.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
