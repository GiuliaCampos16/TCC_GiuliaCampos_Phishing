from __future__ import annotations

from typing import Any, cast

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


from pathlib import Path

import pandas as pd

from tcc_phishing.models import (
    TECHNICAL_COLUMNS,
    load_artifact,
    predict_frame,
    train_sklearn_model,
)


def _corpus() -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    texts: dict[int, list[str]] = {
        0: [
            "reunião do projeto amanhã",
            "segue relatório da aula",
            "convite para seminário acadêmico",
            "ata da reunião semanal",
        ],
        1: [
            "urgente confirme sua senha",
            "clique para evitar bloqueio",
            "ganhou prêmio acesse agora",
            "pague o boleto falso",
        ],
    }
    examples: list[str]
    label: int
    for label, examples in texts.items():
        repetition: int
        for repetition in range(3):
            text: str
            index: int
            for index, text in enumerate(examples):
                if repetition == 2:
                    split: str = "test"
                else:
                    if repetition == 1:
                        split = "validation"
                    else:
                        split = "train"

                row: dict[str, object] = {
                    "record_id": f"{label}-{repetition}-{index}",
                    "text": f"{text} {repetition}",
                    "label": label,
                    "split": split,
                }
                column: str
                for column in TECHNICAL_COLUMNS:
                    row[column] = float(label)

                rows.append(row)

    return pd.DataFrame(rows)


def test_trains_saves_and_predicts_naive_bayes(tmp_path: Path) -> None:
    data: Path = tmp_path / "corpus.csv"
    model: Path = tmp_path / "nb.joblib"
    frame: pd.DataFrame = _corpus()
    frame.to_csv(data, index=False)
    metadata: dict[str, Any] = train_sklearn_model(data, "nb", model)
    assert metadata["name"] == "nb"
    predictions: pd.DataFrame = predict_frame(
        load_artifact(model), cast(pd.DataFrame, frame[frame["split"] == "test"])
    )
    assert set(predictions["prediction"]) <= {0, 1}
    assert predictions["probability_phishing"].between(0, 1).all()


def test_trains_textual_logistic_regression(tmp_path: Path) -> None:
    data: Path = tmp_path / "corpus.csv"
    model: Path = tmp_path / "logreg.joblib"
    frame: pd.DataFrame = _corpus()
    frame.to_csv(data, index=False)
    metadata: dict[str, Any] = train_sklearn_model(data, "logreg", model)
    assert metadata["name"] == "logreg"
    predictions: pd.DataFrame = predict_frame(
        load_artifact(model), cast(pd.DataFrame, frame[frame["split"] == "test"])
    )
    assert predictions["probability_phishing"].between(0, 1).all()


def test_trains_and_predicts_hybrid_without_in_sample_meta_features(
    tmp_path: Path,
) -> None:
    data: Path = tmp_path / "corpus.csv"
    model: Path = tmp_path / "hybrid.joblib"
    frame: pd.DataFrame = _corpus()
    frame.to_csv(data, index=False)
    metadata: dict[str, Any] = train_sklearn_model(data, "hybrid", model)
    assert metadata["name"] == "hybrid"
    predictions: pd.DataFrame = predict_frame(
        load_artifact(model), cast(pd.DataFrame, frame[frame["split"] == "test"])
    )
    assert {"text_probability", "technical_probability"}.issubset(predictions.columns)
    assert predictions["probability_phishing"].between(0, 1).all()
