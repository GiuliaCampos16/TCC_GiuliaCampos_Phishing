"""Modelos clássicos, técnicos e híbridos do experimento."""

from __future__ import annotations

from typing import Any

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import json
from logging import Logger
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

from .logging_utils import get_logger, warn_before_overwrite

LOGGER: Logger = get_logger(__name__)


TECHNICAL_COLUMNS: list[str] = [
    "tech_url_count",
    "tech_unique_domain_count",
    "tech_max_url_length",
    "tech_mean_url_entropy",
    "tech_ip_url_count",
    "tech_punycode_count",
    "tech_anchor_mismatch_count",
    "tech_form_count",
    "tech_password_input_count",
    "tech_script_count",
    "tech_iframe_count",
    "tech_base64_block_count",
    "tech_html_to_text_ratio",
    "tech_attachment_count",
    "tech_suspicious_attachment_count",
    "tech_from_reply_mismatch",
    "tech_from_return_mismatch",
    "tech_spf",
    "tech_dkim",
    "tech_dmarc",
]


def _calibrated_svm(calibration_cv: int = 3) -> Pipeline:
    """Combina sinais lexicais e calibra a margem da SVM em probabilidade."""

    # Palavras capturam vocabulário; caracteres ajudam a representar pequenas
    # variações de escrita sem mudar os limites e pesos do experimento atual.
    features: FeatureUnion = FeatureUnion(
        [
            (
                "word",
                _word_vectorizer(),
            ),
            (
                "char",
                TfidfVectorizer(
                    analyzer="char_wb",
                    ngram_range=(3, 5),
                    min_df=2,
                    sublinear_tf=True,
                    max_features=50_000,
                ),
            ),
        ]
    )
    # LinearSVC produz margens. A calibração sigmoide aprende a convertê-las
    # usando validação cruzada, sem ajustar o classificador no conjunto de teste.
    classifier: CalibratedClassifierCV = CalibratedClassifierCV(
        estimator=LinearSVC(C=1.0, class_weight="balanced"),
        method="sigmoid",
        cv=calibration_cv,
    )
    return Pipeline([("features", features), ("classifier", classifier)])


def build_model(name: str, calibration_cv: int = 3) -> Pipeline:
    """Cria um estimador novo para evitar vazamento entre execuções."""

    if name == "nb":
        return Pipeline(
            [
                (
                    "tfidf",
                    _word_vectorizer(),
                ),
                ("classifier", MultinomialNB(alpha=0.1)),
            ]
        )

    if name == "svm":
        return _calibrated_svm(calibration_cv)

    if name == "logreg":
        return Pipeline(
            [
                (
                    "tfidf",
                    _word_vectorizer(),
                ),
                (
                    "classifier",
                    LogisticRegression(max_iter=2_000, class_weight="balanced"),
                ),
            ]
        )

    if name == "technical":
        return Pipeline(
            [
                ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
                ("scaler", StandardScaler()),
                (
                    "classifier",
                    LogisticRegression(max_iter=2_000, class_weight="balanced"),
                ),
            ]
        )

    raise ValueError(f"Modelo desconhecido: {name}")


def _positive_probability(model: Any, inputs: Any) -> np.ndarray:
    probabilities: np.ndarray = model.predict_proba(inputs)
    classes: list[Any] = list(model.classes_)
    return np.asarray(probabilities[:, classes.index(1)], dtype=float)


def _available_technical_columns(frame: pd.DataFrame) -> list[str]:
    columns: list[str] = []
    column: str
    for column in TECHNICAL_COLUMNS:
        if column in frame.columns:
            columns.append(column)

    if not columns:
        raise ValueError("O corpus não contém atributos técnicos.")

    return columns


def _training_frame(data_path: str | Path) -> pd.DataFrame:
    frame: pd.DataFrame = pd.read_csv(data_path)
    required: set[str] = {"text", "label", "split"}
    missing: set[str] = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {sorted(missing)}")

    return frame[frame["split"].isin(["train", "validation"])].copy()


def train_sklearn_model(
    data_path: str | Path,
    model_name: str,
    output_path: str | Path,
    seed: int = 42,
) -> dict[str, Any]:
    LOGGER.info("Iniciando treinamento do modelo %s.", model_name)
    frame: pd.DataFrame = _training_frame(data_path)
    if frame.empty or frame["label"].nunique() != 2:
        raise ValueError(
            "Treinamento requer exemplos das duas classes em train/validation."
        )

    LOGGER.info("Treinamento com %s mensagens de train/validation.", len(frame))
    y: np.ndarray = frame["label"].astype(int).to_numpy()
    min_class: int = int(frame["label"].value_counts().min())
    if min_class < 2:
        raise ValueError("Treinamento requer pelo menos dois exemplos por classe.")

    calibration_cv: int = max(2, min(3, min_class))

    if model_name == "hybrid":
        validation_scores: dict[str, float]
        text_model_name: str
        text_model_name, validation_scores = _select_text_model(frame)
        artifact: dict[str, Any] = _train_hybrid(
            frame,
            seed=seed,
            calibration_cv=calibration_cv,
            text_model_name=text_model_name,
            validation_scores=validation_scores,
        )
    else:
        model: Pipeline = build_model(model_name, calibration_cv=calibration_cv)
        technical_columns: list[str] = []
        inputs: pd.DataFrame | pd.Series
        if model_name == "technical":
            technical_columns = _available_technical_columns(frame)
            inputs = frame[technical_columns]
        else:
            inputs = frame["text"].fillna("")

        model.fit(inputs, y)
        artifact = {
            "kind": "sklearn",
            "name": model_name,
            "model": model,
            "technical_columns": technical_columns,
            "threshold": 0.5,
        }

    output: Path = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    warn_before_overwrite(output, LOGGER)
    warn_before_overwrite(output.with_suffix(output.suffix + ".json"), LOGGER)
    joblib.dump(artifact, output)
    class_counts: dict[str, int] = {}
    label: Any
    count: Any
    for label, count in frame["label"].value_counts().to_dict().items():
        class_counts[str(label)] = int(count)

    metadata: dict[str, Any] = {
        "kind": artifact["kind"],
        "name": artifact["name"],
        "training_rows": len(frame),
        "seed": seed,
        "classes": class_counts,
    }
    if artifact["kind"] == "hybrid":
        metadata["selected_text_model"] = artifact["selected_text_model"]
        metadata["validation_f1_phishing"] = artifact["validation_f1_phishing"]

    output.with_suffix(output.suffix + ".json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    LOGGER.info("Modelo %s salvo em %s.", model_name, output)
    return metadata


def _select_text_model(frame: pd.DataFrame) -> tuple[str, dict[str, float]]:
    """Seleciona NB ou SVM pelo F1 de phishing na validação."""

    train: Any = frame[frame["split"] == "train"]
    validation: Any = frame[frame["split"] == "validation"]
    if train.empty or validation.empty or train["label"].nunique() != 2:
        raise ValueError(
            "A seleção do modelo textual requer treino e validação com as duas classes."
        )

    train_min_class: int = int(train["label"].value_counts().min())
    if train_min_class < 2:
        raise ValueError(
            "A seleção textual requer ao menos dois exemplos por classe no treino."
        )

    scores: dict[str, float] = {}
    name: str
    for name in ("nb", "svm"):
        candidate: Pipeline = build_model(
            name, calibration_cv=max(2, min(3, train_min_class))
        )
        candidate.fit(train["text"].fillna(""), train["label"].astype(int))
        predicted: np.ndarray = candidate.predict(validation["text"].fillna(""))
        scores[name] = float(
            f1_score(
                validation["label"].astype(int), predicted, pos_label=1, zero_division=0
            )
        )

    # Em empate, SVM é escolhida por incorporar n-gramas de caracteres.
    def selection_score(model_name: str) -> tuple[float, bool]:
        return scores[model_name], model_name == "svm"

    selected: str = max(("nb", "svm"), key=selection_score)
    return selected, scores


def _train_hybrid(
    frame: pd.DataFrame,
    seed: int,
    calibration_cv: int,
    text_model_name: str,
    validation_scores: dict[str, float],
) -> dict[str, Any]:
    """Treina fusão tardia com predições fora da dobra.

    O meta-modelo nunca recebe uma probabilidade produzida por um modelo que viu
    a mesma linha durante o ajuste. Depois disso, os dois modelos base são
    reajustados em todo o conjunto de desenvolvimento.
    """

    y: np.ndarray = frame["label"].astype(int).to_numpy()
    technical_columns: list[str] = _available_technical_columns(frame)
    min_class: int = int(frame["label"].value_counts().min())
    folds: int = max(2, min(5, min_class))
    LOGGER.debug(
        "Híbrido: %s dobras; seed=%s; calibração=%s.", folds, seed, calibration_cv
    )
    splitter: StratifiedKFold = StratifiedKFold(
        n_splits=folds, shuffle=True, random_state=seed
    )
    oof: np.ndarray = np.zeros((len(frame), 2), dtype=float)

    holdout_index: np.ndarray
    train_index: np.ndarray
    for train_index, holdout_index in splitter.split(frame, y):
        fold_min_class: int = int(pd.Series(y[train_index]).value_counts().min())
        fold_cv: int = max(2, min(calibration_cv, fold_min_class))
        text_model: Pipeline = build_model(text_model_name, calibration_cv=fold_cv)
        technical_model: Pipeline = build_model("technical")
        text_model.fit(frame.iloc[train_index]["text"].fillna(""), y[train_index])
        technical_model.fit(frame.iloc[train_index][technical_columns], y[train_index])
        oof[holdout_index, 0] = _positive_probability(
            text_model, frame.iloc[holdout_index]["text"].fillna("")
        )
        oof[holdout_index, 1] = _positive_probability(
            technical_model, frame.iloc[holdout_index][technical_columns]
        )

    meta_model: LogisticRegression = LogisticRegression(
        max_iter=1_000, class_weight="balanced", random_state=seed
    )
    meta_model.fit(oof, y)
    text_model = build_model(text_model_name, calibration_cv=calibration_cv)
    technical_model = build_model("technical")
    text_model.fit(frame["text"].fillna(""), y)
    technical_model.fit(frame[technical_columns], y)
    return {
        "kind": "hybrid",
        "name": "hybrid",
        "text_model": text_model,
        "technical_model": technical_model,
        "meta_model": meta_model,
        "technical_columns": technical_columns,
        "selected_text_model": text_model_name,
        "validation_f1_phishing": validation_scores,
        "threshold": 0.5,
    }


def load_artifact(path: str | Path) -> dict[str, Any]:
    LOGGER.debug("Carregando artefato do classificador.")
    artifact: dict[str, Any] = joblib.load(path)
    if not isinstance(artifact, dict) or "kind" not in artifact:
        raise ValueError("Artefato de modelo inválido.")

    return artifact


def predict_frame(artifact: dict[str, Any], frame: pd.DataFrame) -> pd.DataFrame:
    """Retorna uma cópia com probabilidade e classe predita."""

    output: pd.DataFrame = frame.copy()
    if artifact["kind"] == "hybrid":
        columns: list[str] = artifact["technical_columns"]
        text_probability: np.ndarray = _positive_probability(
            artifact["text_model"], output["text"].fillna("")
        )
        technical_probability: np.ndarray = _positive_probability(
            artifact["technical_model"], output[columns]
        )
        probability: np.ndarray = _positive_probability(
            artifact["meta_model"],
            np.column_stack([text_probability, technical_probability]),
        )
        output["text_probability"] = text_probability
        output["technical_probability"] = technical_probability
    elif artifact["name"] == "technical":
        probability = _positive_probability(
            artifact["model"], output[artifact["technical_columns"]]
        )
    else:
        probability = _positive_probability(
            artifact["model"], output["text"].fillna("")
        )

    output["probability_phishing"] = probability
    output["prediction"] = (
        probability >= float(artifact.get("threshold", 0.5))
    ).astype(int)
    return output


def _word_vectorizer() -> TfidfVectorizer:
    """Cria TF-IDF independente para cada treino, sem compartilhar vocabulário."""
    return TfidfVectorizer(
        analyzer="word",
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.98,
        sublinear_tf=True,
        max_features=50_000,
    )
