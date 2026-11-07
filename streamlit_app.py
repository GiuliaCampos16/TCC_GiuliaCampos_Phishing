"""Protótipo local; execute com `streamlit run streamlit_app.py`."""

from __future__ import annotations

from logging import Logger
from pathlib import Path

import pandas as pd
import streamlit as st

from tcc_phishing.anonymize import anonymize_text
from tcc_phishing.email_parser import ParsedEmail, parse_eml_bytes
from tcc_phishing.features import extract_technical_features
from tcc_phishing.logging_utils import get_logger, setup_logging
from tcc_phishing.models import load_artifact, predict_frame


st.set_page_config(page_title="Detecção experimental de phishing", page_icon="🛡️")
setup_logging()
LOGGER: Logger = get_logger("streamlit_app")
st.title("Detecção experimental de phishing em português")
st.warning("Protótipo acadêmico: o resultado não substitui a análise de um profissional de segurança.")

model_path = st.sidebar.text_input("Artefato do modelo", "artifacts/svm.joblib")
mode = st.radio("Entrada", ["Arquivo .eml", "Texto"], horizontal=True)
parsed: ParsedEmail | None = None
error: Exception
if mode == "Arquivo .eml":
    upload = st.file_uploader("Selecione um e-mail", type=["eml"])
    if upload is not None:
        try:
            parsed = parse_eml_bytes(upload.getvalue())
        except Exception as error:
            LOGGER.error("Falha ao ler e-mail enviado (%s).", type(error).__name__)
            raise
else:
    text = st.text_area("Cole assunto e corpo", height=260)
    if text.strip():
        parsed = ParsedEmail(body_text=text)

if st.button("Analisar", type="primary", disabled=parsed is None):
    if not Path(model_path).exists():
        LOGGER.warning("Análise cancelada: artefato do modelo não encontrado.")
        st.error("Modelo não encontrado. Treine um artefato ou ajuste o caminho na barra lateral.")
    else:
        LOGGER.info("Iniciando análise interativa.")
        try:
            technical: dict[str, float] = extract_technical_features(parsed)
            subject: str = anonymize_text(parsed.subject, parsed.known_names)
            body: str = anonymize_text(parsed.body_text, parsed.known_names)
            row: dict[str, str | float] = {"text": f"{subject}\n{body}".strip(), **technical}
            prediction: pd.Series = predict_frame(load_artifact(model_path), pd.DataFrame([row])).iloc[0]
        except Exception as error:
            LOGGER.error("Falha na análise interativa (%s).", type(error).__name__)
            raise
        probability = float(prediction["probability_phishing"])
        label = "PHISHING" if int(prediction["prediction"]) == 1 else "LEGÍTIMO"
        st.metric("Classificação", label, f"{probability:.1%} de probabilidade de phishing")
        LOGGER.info("Análise interativa concluída.")
