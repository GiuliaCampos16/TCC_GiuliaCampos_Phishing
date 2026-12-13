"""Protótipo local de classificação com modelos salvos pelo projeto."""

from __future__ import annotations

import argparse
from logging import Logger
from pathlib import Path
from typing import TYPE_CHECKING

import pandas as pd
import streamlit as st

from tcc_phishing.email_parser import ParsedEmail, parse_eml_bytes
from tcc_phishing.inference import prepare_prediction_row
from tcc_phishing.logging_utils import get_logger, setup_logging
from tcc_phishing.models import load_artifact, predict_frame

if TYPE_CHECKING:
    from streamlit.runtime.uploaded_file_manager import UploadedFile

DEFAULT_MODELS_DIR: Path = Path(__file__).resolve().parent / "artifacts" / "execucoes"
LOGGER: Logger = get_logger("streamlit_app")


def _discover_models(models_dir: Path) -> dict[str, Path]:
    """Lista caminhos de artefatos sem desserializar seus conteúdos."""
    models: dict[str, Path] = {}
    candidate: Path
    for candidate in models_dir.rglob("*.joblib"):
        if not candidate.is_file():
            continue

        resolved_path: Path = candidate.resolve()
        if resolved_path.is_relative_to(models_dir):
            # Inclui a rodada e a subpasta para distinguir nomes repetidos.
            label: str = candidate.relative_to(models_dir).as_posix()
            models[label] = resolved_path

    return models


def _analyze_message(parsed: ParsedEmail, model_path: Path, model_label: str) -> None:
    LOGGER.info("Iniciando análise interativa com %s.", model_label)
    error: Exception
    try:
        frame: pd.DataFrame
        _: dict[str, float]
        frame, _ = prepare_prediction_row(parsed, include_metadata=False)
        prediction: pd.Series = predict_frame(load_artifact(model_path), frame).iloc[0]
    except FileNotFoundError:
        LOGGER.warning(
            "Artefato selecionado indisponível: %s (FileNotFoundError).", model_label
        )
        st.error(
            "O modelo selecionado não está mais disponível. Escolha outro na barra lateral."
        )
        return
    except Exception as error:
        LOGGER.error("Falha na análise com %s (%s).", model_label, type(error).__name__)
        st.error(
            "Não foi possível usar este modelo. Confira a compatibilidade do artefato ou selecione outro."
        )
        return

    probability: float = float(prediction["probability_phishing"])
    label: str = "LEGÍTIMO"
    if int(prediction["prediction"]) == 1:
        label = "PHISHING"

    st.metric("Classificação", label, f"{probability:.1%} de probabilidade de phishing")
    LOGGER.info("Análise interativa concluída com %s.", model_label)


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--models-dir",
        type=Path,
        default=DEFAULT_MODELS_DIR,
        help="Pasta onde buscar arquivos .joblib (padrão: artifacts/execucoes).",
    )
    args: argparse.Namespace = parser.parse_args()

    st.set_page_config(page_title="Detecção experimental de phishing", page_icon="🛡️")
    setup_logging()
    st.title("Detecção experimental de phishing em português")
    st.warning(
        "Protótipo acadêmico: o resultado não substitui a análise de um profissional de segurança."
    )

    models: dict[str, Path] = {}
    models_dir: Path = args.models_dir
    error: Exception
    try:
        models_dir = models_dir.resolve()
        models = _discover_models(models_dir)
    except (OSError, RuntimeError) as error:
        LOGGER.warning("Falha ao consultar a pasta de modelos (%s).", type(error).__name__)
        st.sidebar.error(
            "Não foi possível consultar a pasta de modelos. Confira o caminho e as permissões."
        )
    else:
        if not models:
            st.sidebar.info(f"Salve um modelo .joblib em {models_dir} para começar.")

    selected_model: str | None = st.sidebar.selectbox(
        "Modelo",
        sorted(models),
        index=None,
        disabled=not models,
        placeholder="Selecione um modelo",
    )

    mode: str | None = st.radio("Entrada", ["Arquivo .eml", "Texto"], horizontal=True)
    parsed: ParsedEmail | None = None
    if mode == "Arquivo .eml":
        upload: UploadedFile | None = st.file_uploader(
            "Selecione um e-mail", type=["eml"]
        )
        if upload is not None:
            try:
                parsed = parse_eml_bytes(upload.getvalue())
            except Exception as error:
                LOGGER.error("Falha ao ler e-mail enviado (%s).", type(error).__name__)
                raise
    elif mode == "Texto":
        message: str = st.text_area("Cole assunto e corpo", height=260)
        if message.strip():
            parsed = ParsedEmail(body_text=message)

    model_path: Path | None = None
    if selected_model is not None:
        model_path = models.get(selected_model)

    if st.button("Analisar", type="primary", disabled=parsed is None or model_path is None):
        assert parsed is not None and model_path is not None and selected_model is not None
        _analyze_message(parsed, model_path, selected_model)


if __name__ == "__main__":
    main()
