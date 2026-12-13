"""Contratos das integrações opcionais, sem rede, GPU ou geração acadêmica oficial."""

from __future__ import annotations

from typing import Any, TextIO

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.

from email.message import Message
import csv
import json
import subprocess
import sys
import urllib.error
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest

from scripts import collect_rnp_catalog, download_public_data
from tcc_phishing import bert_model, llm_model, models
from tcc_phishing.inference import prepare_prediction_row
from tcc_phishing.email_parser import ParsedEmail
from tcc_phishing.logging_utils import (
    get_logger,
    run_logged_script,
    setup_logging,
    warn_before_overwrite,
)

from .test_logging import isolated_project_logger

STREAMLIT_APP: Path = Path(__file__).resolve().parents[1] / "streamlit_app.py"


def test_streamlit_lists_runs_and_loads_only_the_selected_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("streamlit", reason="O teste da interface usa o extra app.")
    from streamlit.testing.v1 import AppTest

    models_dir: Path = tmp_path / "modelos locais"
    first_label: str = "execucao-01/principal/nb.joblib"
    second_label: str = "execucao-02/exploratorios/nb.joblib"
    first_model: Path = models_dir / first_label
    second_model: Path = models_dir / second_label
    first_model.parent.mkdir(parents=True)
    second_model.parent.mkdir(parents=True)
    first_model.touch()
    second_model.touch()
    first_model.with_suffix(".joblib.json").touch()
    (models_dir / "pasta.joblib").mkdir()

    # Simula artefato inválido com uma exceção que não deve aparecer na interface.
    private_value: str = "CONTEUDO_PRIVADO_SIMULADO"
    load_model: Mock = Mock(side_effect=ValueError(private_value))
    monkeypatch.setattr(models, "load_artifact", load_model)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [str(STREAMLIT_APP), "--models-dir", str(models_dir)])

    app: AppTest = AppTest.from_file(STREAMLIT_APP, default_timeout=10).run()
    assert not app.exception
    assert app.sidebar.selectbox[0].options == [first_label, second_label]
    assert app.sidebar.selectbox[0].value is None
    assert app.button[0].disabled

    app.sidebar.selectbox[0].select(first_label).run()
    app.sidebar.selectbox[0].select(second_label).run()
    app.radio[0].set_value("Texto").run()
    load_model.assert_not_called()
    assert app.button[0].disabled

    app.text_area[0].set_value("Mensagem sintética para avaliação da interface.").run()
    assert not app.button[0].disabled
    app.button[0].click().run()
    load_model.assert_called_once_with(second_model.resolve())
    assert not app.exception
    assert not app.metric
    assert "Não foi possível usar este modelo" in app.error[0].value
    assert private_value not in app.error[0].value
    log_path: Path = tmp_path / "logs" / "tcc_phishing.log"
    log_contents: str = log_path.read_text(encoding="utf-8")
    assert "ValueError" in log_contents
    assert private_value not in log_contents

    load_model.side_effect = FileNotFoundError()
    app.button[0].click().run()
    assert not app.exception
    assert "não está mais disponível" in app.error[0].value


@pytest.mark.parametrize("create_dir", [False, True])
def test_streamlit_guides_user_when_there_are_no_models(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, create_dir: bool
) -> None:
    pytest.importorskip("streamlit", reason="O teste da interface usa o extra app.")
    from streamlit.testing.v1 import AppTest

    models_dir: Path = tmp_path / "modelos"
    if create_dir:
        models_dir.mkdir()

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [str(STREAMLIT_APP), "--models-dir", str(models_dir)])
    app: AppTest = AppTest.from_file(STREAMLIT_APP, default_timeout=10).run()
    assert not app.exception
    assert app.sidebar.selectbox[0].disabled
    assert app.sidebar.selectbox[0].options == []
    assert "Salve um modelo .joblib" in app.sidebar.info[0].value
    assert app.button[0].disabled


class ModernArguments:
    """Simula a assinatura moderna, sem importar Transformers."""

    def __init__(self, eval_strategy: str, **kwargs: Any) -> None:
        self.values: dict[str, Any] = kwargs
        self.values["eval_strategy"] = eval_strategy


class LegacyArguments:
    """Simula a assinatura antiga de avaliação."""

    def __init__(self, evaluation_strategy: str, **kwargs: Any) -> None:
        self.values: dict[str, Any] = kwargs
        self.values["evaluation_strategy"] = evaluation_strategy


@pytest.mark.parametrize("modern", [True, False])
def test_bert_training_arguments_preserve_version_compatibility(
    tmp_path: Path, modern: bool
) -> None:
    arguments_class: type[ModernArguments] | type[LegacyArguments] = LegacyArguments
    expected_key: str = "evaluation_strategy"
    if modern:
        arguments_class = ModernArguments
        expected_key = "eval_strategy"

    modules: dict[str, Any] = {
        "torch": SimpleNamespace(
            cuda=SimpleNamespace(is_available=Mock(return_value=False))
        ),
        "TrainingArguments": arguments_class,
    }
    arguments: Any = bert_model._training_arguments(modules, tmp_path, 42, 3, 8, 2)
    assert arguments.values[expected_key] == "epoch"
    assert arguments.values["seed"] == arguments.values["data_seed"] == 42
    assert arguments.values["gradient_accumulation_steps"] == 2
    assert arguments.values["metric_for_best_model"] == "f1_phishing"
    assert arguments.values["fp16"] is False


def test_bert_tokenization_keeps_requested_training_limit() -> None:
    tokenizer: Mock = Mock(return_value={"input_ids": [[1, 2]]})
    train_dataset: Mock = Mock()
    validation_dataset: Mock = Mock()
    bert_model._tokenize_datasets(tokenizer, train_dataset, validation_dataset, 37)

    callback: Any = train_dataset.map.call_args.args[0]
    callback({"text": ["mensagem sintética"]})
    tokenizer.assert_called_once_with(
        ["mensagem sintética"], truncation=True, max_length=37
    )
    assert train_dataset.map.call_args.kwargs["remove_columns"] == ["text"]
    assert validation_dataset.map.call_args.kwargs["batched"] is True


def test_bert_training_saves_checkpoint_and_manifest_without_gpu(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data: Path = tmp_path / "corpus.csv"
    pd.DataFrame(
        {
            "text": ["texto treino", "texto validação"],
            "label": [0, 1],
            "split": ["train", "validation"],
        }
    ).to_csv(data, index=False)
    tokenizer: Mock = Mock()
    trainer_factory: Mock = Mock()
    modules: dict[str, Any] = {
        "torch": SimpleNamespace(
            cuda=SimpleNamespace(is_available=Mock(return_value=False))
        ),
        "Dataset": SimpleNamespace(from_pandas=Mock(side_effect=[Mock(), Mock()])),
        "AutoTokenizer": SimpleNamespace(from_pretrained=Mock(return_value=tokenizer)),
        "AutoModel": SimpleNamespace(from_pretrained=Mock(return_value=Mock())),
        "TrainingArguments": ModernArguments,
        "DataCollator": Mock(),
        "EarlyStopping": Mock(),
        "Trainer": trainer_factory,
    }
    monkeypatch.setattr(bert_model, "_imports", Mock(return_value=modules))
    manifest: dict = bert_model.train_bert(data, tmp_path / "model", max_length=37)

    trainer_factory.return_value.train.assert_called_once_with()
    trainer_factory.return_value.save_model.assert_called_once_with(
        str(tmp_path / "model")
    )
    tokenizer.save_pretrained.assert_called_once_with(str(tmp_path / "model"))
    assert manifest == json.loads(
        (tmp_path / "model/tcc_model.json").read_text(encoding="utf-8")
    )
    assert manifest["max_length"] == 37 and manifest["positive_label"] == 1

    callback: Any = trainer_factory.call_args.kwargs["compute_metrics"]
    metrics: dict[str, float] = callback(
        SimpleNamespace(
            label_ids=np.array([0, 1]), predictions=np.array([[1, 0], [0, 1]])
        )
    )
    assert metrics["f1_phishing"] == 1.0


def test_llm_row_failure_is_preserved_without_private_logging(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data: Path = tmp_path / "corpus.csv"
    output: Path = tmp_path / "predictions.csv"
    pd.DataFrame(
        {
            "record_id": ["a", "b"],
            "text": ["PRIVATE_BODY", "outro texto"],
            "label": [1, 0],
            "split": ["test", "test"],
        }
    ).to_csv(data, index=False)
    classifier: Mock = Mock()
    classifier.classify.side_effect = [
        ValueError("PRIVATE_EXCEPTION"),
        ({"classe": "legitimo", "confianca": 0.8}, "PRIVATE_RAW_RESPONSE"),
    ]
    monkeypatch.setattr(llm_model, "TransformersLLM", Mock(return_value=classifier))
    setup_logging(tmp_path / "execution.log")

    predictions: pd.DataFrame = llm_model.evaluate_llm(data, output)
    contents: str = (tmp_path / "execution.log").read_text(encoding="utf-8")
    assert predictions["prediction"].tolist() == [-1, 0]
    assert pd.isna(predictions.iloc[0]["probability_phishing"])
    assert predictions.iloc[1]["probability_phishing"] == pytest.approx(0.2)
    assert "PRIVATE_EXCEPTION" in output.read_text(encoding="utf-8")
    assert "PRIVATE_" not in contents
    assert "ValueError" in contents


def test_collector_json_stdout_and_outputs_with_simulated_pages(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pages: Mock = Mock(
        side_effect=[
            '<a href="/frauds/7">item</a>',
            "<h2>Exemplo</h2><h4>Assunto da mensagem: Alerta</h4><h4>Conteúdo da mensagem</h4><pre>Texto sintético para auditoria</pre>",
        ]
    )
    monkeypatch.setattr(collect_rnp_catalog, "fetch", pages)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "collect_rnp_catalog.py",
            "--target",
            "1",
            "--delay",
            "0",
            "--max-pages",
            "1",
            "--output",
            str(tmp_path),
        ],
    )
    setup_logging(tmp_path / "execution.log")
    collect_rnp_catalog.main()

    report: dict = json.loads(capsys.readouterr().out)
    assert report["registros_incluidos"] == 1
    assert pages.call_count == 2
    handle: TextIO
    with (tmp_path / "rnp.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows: list[dict[str, str]] = list(csv.DictReader(handle))

    assert rows[0]["record_id"] == "rnp-7" and rows[0]["label"] == "1"


def test_monthly_404_is_recoverable_and_has_no_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    download: Mock = Mock(
        side_effect=urllib.error.HTTPError(
            "https://example.invalid", 404, "ausente", Message(), None
        )
    )
    monkeypatch.setattr(download_public_data, "download", download)
    target: Path = tmp_path / "month.mbox"
    assert (
        download_public_data._fetch_monthly("https://example.invalid", target) is False
    )
    assert not target.exists()


def test_interactive_preparation_preserves_consumer_columns() -> None:
    message: ParsedEmail = ParsedEmail(
        subject="Reunião", body_text="Escreva para pessoa@example.invalid"
    )
    cli_frame: pd.DataFrame
    app_frame: pd.DataFrame
    cli_features: dict[str, float]
    app_features: dict[str, float]
    cli_frame, cli_features = prepare_prediction_row(message)
    app_frame, app_features = prepare_prediction_row(message, include_metadata=False)
    assert cli_frame.iloc[0]["record_id"] == "interactive"
    assert "record_id" not in app_frame.columns
    assert cli_frame.iloc[0]["text"] == app_frame.iloc[0]["text"]
    assert "<EMAIL>" in cli_frame.iloc[0]["text"]
    assert cli_features == app_features


def test_academic_composition_and_compilation_are_isolated(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pytest.importorskip("PIL", reason="Composição acadêmica usa o extra presentation.")
    from scripts import build_presentation

    if not (build_presentation.FONT_DIR / "arial.ttf").exists():
        pytest.skip("Composição de referência exige arquivos Arial locais.")

    monkeypatch.setattr(build_presentation, "SLIDES", [])
    monkeypatch.setattr(build_presentation, "OUT", tmp_path)
    build_presentation.content()
    build_presentation.notes_from_markdown()
    pptx: Path = tmp_path / "slides.pptx"
    build_presentation.make_pptx(pptx)
    archive: ZipFile
    with ZipFile(pptx) as archive:
        assert "ppt/slides/slide12.xml" in archive.namelist()
        assert "ppt/notesSlides/notesSlide12.xml" in archive.namelist()

    latex_directory: Path = tmp_path / "latex"
    latex_directory.mkdir()

    def make_temporary_directory(prefix: str) -> str:
        return str(latex_directory)

    monkeypatch.setattr(
        build_presentation.tempfile, "mkdtemp", make_temporary_directory
    )
    assert build_presentation._compose_slide_latex() == latex_directory
    assert "\\begin{document}" in (latex_directory / "slides.tex").read_text(
        encoding="utf-8"
    )
    (latex_directory / "slides.pdf").write_bytes(b"%PDF synthetic")
    runner: Mock = Mock(
        return_value=subprocess.CompletedProcess(["xelatex"], 0, stdout="OK")
    )
    monkeypatch.setattr(build_presentation.subprocess, "run", runner)
    build_presentation._compile_slide_pdf(latex_directory, tmp_path / "compiled.pdf")
    assert runner.call_count == 2
    assert (tmp_path / "compiled.pdf").read_bytes() == b"%PDF synthetic"


def test_overwrite_warning_does_not_change_existing_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    target: Path = tmp_path / "existing.csv"
    target.write_text("preservado", encoding="utf-8")
    setup_logging(tmp_path / "execution.log")
    warn_before_overwrite(target, get_logger(__name__))
    assert "WARNING |" in capsys.readouterr().err
    assert target.read_text(encoding="utf-8") == "preservado"


@pytest.mark.parametrize("exit_code", [0, 3])
def test_script_runner_preserves_exit_code_and_caller_location(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, exit_code: int
) -> None:
    monkeypatch.chdir(tmp_path)

    def operation() -> None:
        raise SystemExit(exit_code)

    captured: pytest.ExceptionInfo[SystemExit]
    with pytest.raises(SystemExit) as captured:
        run_logged_script(operation, get_logger("scripts.synthetic"))

    contents: str = (tmp_path / "logs/tcc_phishing.log").read_text(encoding="utf-8")
    assert captured.value.code == exit_code
    assert "test_runtime_contracts.py:" in contents
    if exit_code:
        assert "ERROR |" in contents
    else:
        assert "ERROR |" not in contents
