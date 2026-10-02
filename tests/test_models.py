from pathlib import Path

import pandas as pd

from tcc_phishing.models import TECHNICAL_COLUMNS, load_artifact, predict_frame, train_sklearn_model


def _corpus() -> pd.DataFrame:
    rows = []
    texts = {
        0: ["reunião do projeto amanhã", "segue relatório da aula", "convite para seminário acadêmico", "ata da reunião semanal"],
        1: ["urgente confirme sua senha", "clique para evitar bloqueio", "ganhou prêmio acesse agora", "pague o boleto falso"],
    }
    for label, examples in texts.items():
        for repetition in range(3):
            for index, text in enumerate(examples):
                split = "test" if repetition == 2 else ("validation" if repetition == 1 else "train")
                row = {"record_id": f"{label}-{repetition}-{index}", "text": f"{text} {repetition}", "label": label, "split": split}
                row.update({column: float(label) for column in TECHNICAL_COLUMNS})
                rows.append(row)
    return pd.DataFrame(rows)


def test_trains_saves_and_predicts_naive_bayes(tmp_path: Path):
    data = tmp_path / "corpus.csv"
    model = tmp_path / "nb.joblib"
    frame = _corpus()
    frame.to_csv(data, index=False)
    metadata = train_sklearn_model(data, "nb", model)
    assert metadata["name"] == "nb"
    predictions = predict_frame(load_artifact(model), frame[frame["split"] == "test"])
    assert set(predictions["prediction"]) <= {0, 1}
    assert predictions["probability_phishing"].between(0, 1).all()


def test_trains_textual_logistic_regression(tmp_path: Path):
    data = tmp_path / "corpus.csv"
    model = tmp_path / "logreg.joblib"
    frame = _corpus()
    frame.to_csv(data, index=False)
    metadata = train_sklearn_model(data, "logreg", model)
    assert metadata["name"] == "logreg"
    predictions = predict_frame(load_artifact(model), frame[frame["split"] == "test"])
    assert predictions["probability_phishing"].between(0, 1).all()


def test_trains_and_predicts_hybrid_without_in_sample_meta_features(tmp_path: Path):
    data = tmp_path / "corpus.csv"
    model = tmp_path / "hybrid.joblib"
    frame = _corpus()
    frame.to_csv(data, index=False)
    metadata = train_sklearn_model(data, "hybrid", model)
    assert metadata["name"] == "hybrid"
    predictions = predict_frame(load_artifact(model), frame[frame["split"] == "test"])
    assert {"text_probability", "technical_probability"}.issubset(predictions.columns)
    assert predictions["probability_phishing"].between(0, 1).all()
