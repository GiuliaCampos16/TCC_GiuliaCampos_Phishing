from __future__ import annotations

from typing import Any

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import pandas as pd

from tcc_phishing.evaluation import external_source_summary


def test_external_sources_are_reported_by_their_observable_error_type() -> None:
    predictions: pd.DataFrame = pd.DataFrame(
        {
            "source": ["rnp", "rnp", "debian", "debian"],
            "label": [1, 1, 0, 0],
            "prediction": [1, 0, 1, 0],
            "probability_phishing": [0.9, 0.4, 0.8, 0.1],
        }
    )
    report: dict[str, dict[Any, Any]] = external_source_summary(predictions)
    assert report["rnp"]["evaluation_type"] == "phishing_only"
    assert report["rnp"]["recall_phishing"] == 0.5
    assert report["debian"]["evaluation_type"] == "legitimate_only"
    assert report["debian"]["false_positive_rate"] == 0.5
