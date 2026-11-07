from __future__ import annotations

from typing import Any

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


from pathlib import Path

import pandas as pd

from tcc_phishing.prepare import assign_campaigns, grouped_split, iter_source


def test_campaigns_never_cross_splits() -> None:
    frame: pd.DataFrame = pd.DataFrame(
        {
            "label": [1, 1, 1, 0, 0, 0],
            "text": [
                "urgente clique agora protocolo 123",
                "urgente clique agora protocolo 999",
                "confirme a senha no banco",
                "ata da reunião do projeto",
                "ata da reunião do projeto hoje",
                "segue o trabalho da disciplina",
            ],
        }
    )
    frame["campaign_id"] = assign_campaigns(frame, threshold=0.70)
    frame["split"] = grouped_split(
        frame, {"train": 0.70, "validation": 0.15, "test": 0.15}, seed=42
    )
    assert frame.groupby("campaign_id")["split"].nunique().max() == 1


def test_csv_source_uses_configured_subject_date_and_id(tmp_path: Path) -> None:
    path: Path = tmp_path / "rnp.csv"
    pd.DataFrame(
        [
            {
                "record_id": "rnp-123",
                "assunto": "Atualize seu cadastro",
                "texto": "Acesse o portal para regularizar a situação.",
                "data_inclusao": "20/09/26",
            }
        ]
    ).to_csv(path, index=False)
    source: dict[str, object] = {
        "name": "rnp_catalogo",
        "path": str(path),
        "format": "csv",
        "label": 1,
        "role": "external",
        "text_column": "texto",
        "subject_column": "assunto",
        "date_column": "data_inclusao",
        "id_column": "record_id",
    }

    record: dict[str, Any] = next(iter_source(source))

    assert record["subject"] == "Atualize seu cadastro"
    assert record["date"] == "20/09/26"
    assert record["text"].startswith("Atualize seu cadastro\n")
