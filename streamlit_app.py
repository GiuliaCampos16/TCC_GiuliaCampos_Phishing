"""Protótipo local; execute com `streamlit run streamlit_app.py`."""

from __future__ import annotations

from typing import Any

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


from logging import Logger
from pathlib import Path

import pandas as pd
import streamlit as st

from tcc_phishing.anonymize import anonymize_text
from tcc_phishing.email_parser import ParsedEmail, parse_eml_bytes
from tcc_phishing.inference import prepare_prediction_row
from tcc_phishing.logging_utils import get_logger, setup_logging
from tcc_phishing.models import load_artifact, predict_frame

st.set_page_config(page_title="Detecção experimental de phishing", page_icon="🛡️")
setup_logging()
LOGGER: Logger = get_logger("streamlit_app")
st.title("Detecção experimental de phishing em português")
st.warning(
    "Protótipo acadêmico: o resultado não substitui a análise de um profissional de segurança."
)

model_path: Any = st.sidebar.text_input("Artefato do modelo", "artifacts/svm.joblib")
mode: Any = st.radio("Entrada", ["Arquivo .eml", "Texto"], horizontal=True)
parsed: ParsedEmail | None = None
error: Exception
if mode == "Arquivo .eml":
    upload: Any = st.file_uploader("Selecione um e-mail", type=["eml"])
    if upload is not None:
        try:
            parsed = parse_eml_bytes(upload.getvalue())
        except Exception as error:
            LOGGER.error("Falha ao ler e-mail enviado (%s).", type(error).__name__)
            raise
else:
    text: Any = st.text_area("Cole assunto e corpo", height=260)
    if text.strip():
        parsed = ParsedEmail(body_text=text)

if st.button("Analisar", type="primary", disabled=parsed is None):
    # O botão fica desabilitado sem mensagem; a asserção explicita esse contrato.
    assert parsed is not None
    if not Path(model_path).exists():
        LOGGER.warning("Análise cancelada: artefato do modelo não encontrado.")
        st.error(
            "Modelo não encontrado. Treine um artefato ou ajuste o caminho na barra lateral."
        )
    else:
        LOGGER.info("Iniciando análise interativa.")
        try:
            frame: pd.DataFrame
            technical: dict[str, float]
            frame, technical = prepare_prediction_row(parsed, include_metadata=False)
            prediction: pd.Series = predict_frame(
                load_artifact(model_path), frame
            ).iloc[0]
        except Exception as error:
            LOGGER.error("Falha na análise interativa (%s).", type(error).__name__)
            raise

        probability: float = float(prediction["probability_phishing"])
        label: str = "LEGÍTIMO"
        if int(prediction["prediction"]) == 1:
            label = "PHISHING"

        st.metric(
            "Classificação", label, f"{probability:.1%} de probabilidade de phishing"
        )
        LOGGER.info("Análise interativa concluída.")
