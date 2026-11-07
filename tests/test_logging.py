"""Contratos do logging e da separação entre diagnóstico e JSON da CLI."""

from __future__ import annotations

import inspect
import json
import logging
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from types import FrameType

import pytest
from _pytest.capture import CaptureResult

from tcc_phishing.logging_utils import get_logger, setup_logging

PROJECT_ROOT: Path = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def isolated_project_logger() -> Iterator[None]:
    """Restaura os handlers do processo e fecha os arquivos abertos pelos testes."""

    logger: logging.Logger = logging.getLogger("tcc_phishing")
    original_handlers: list[logging.Handler] = logger.handlers[:]
    original_level: int = logger.level
    original_propagation: bool = logger.propagate
    handler: logging.Handler
    logger.handlers = []

    try:
        yield
    finally:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()

        logger.handlers = original_handlers
        logger.setLevel(original_level)
        logger.propagate = original_propagation


def test_logs_levels_utf8_and_actual_source_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_path: Path = tmp_path / "nested" / "execution.log"
    logger: logging.Logger = get_logger("scripts.example")
    setup_logging(log_path)

    source_frame: FrameType | None = inspect.currentframe()
    assert source_frame is not None
    source_line: int = source_frame.f_lineno + 1
    logger.info("Preparação concluída: ação e revisão.")
    logger.debug("diagnóstico oculto")
    logger.warning("Aviso de exemplo")
    logger.error("Erro de exemplo")

    captured: CaptureResult[str] = capsys.readouterr()
    contents: str = log_path.read_text(encoding="utf-8")
    assert captured.out == ""
    assert captured.err == contents
    assert f"test_logging.py:{source_line}" in contents
    assert "INFO | tcc_phishing.scripts.example |" in contents
    assert "Preparação concluída: ação e revisão." in contents
    assert "WARNING |" in contents and "ERROR |" in contents
    assert "diagnóstico oculto" not in contents

    setup_logging(log_path, verbose=True)
    logger.debug("diagnóstico visível")
    assert "diagnóstico visível" in log_path.read_text(encoding="utf-8")
    assert "diagnóstico visível" in capsys.readouterr().err


def test_reconfiguration_appends_without_duplicates_and_preserves_external_handlers(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    project_logger: logging.Logger = logging.getLogger("tcc_phishing")
    root_logger: logging.Logger = logging.getLogger()
    root_handlers: list[logging.Handler] = root_logger.handlers[:]
    external_handler: logging.NullHandler = logging.NullHandler()
    project_logger.addHandler(external_handler)
    logger: logging.Logger = get_logger("tcc_phishing.prepare")
    first_path: Path = tmp_path / "first.log"
    second_path: Path = tmp_path / "second.log"

    setup_logging(first_path)
    logger.info("primeiro registro")
    setup_logging(first_path)
    logger.info("segundo registro")
    setup_logging(second_path)
    logger.info("terceiro registro")

    assert external_handler in project_logger.handlers
    assert root_logger.handlers == root_handlers
    assert len(project_logger.handlers) == 3
    assert first_path.read_text(encoding="utf-8").count("primeiro registro") == 1
    assert first_path.read_text(encoding="utf-8").count("segundo registro") == 1
    assert "terceiro registro" not in first_path.read_text(encoding="utf-8")
    assert second_path.read_text(encoding="utf-8").count("terceiro registro") == 1
    assert capsys.readouterr().err.count("terceiro registro") == 1


def test_file_failure_keeps_console_available(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    blocker: Path = tmp_path / "not_a_directory"
    blocker.write_text("arquivo existente", encoding="utf-8")

    setup_logging(blocker / "execution.log")
    get_logger(__name__).info("execução continua")

    captured: CaptureResult[str] = capsys.readouterr()
    assert "WARNING |" in captured.err
    assert "usando somente o console" in captured.err
    assert "execução continua" in captured.err
    assert blocker.read_text(encoding="utf-8") == "arquivo existente"


def test_import_does_not_configure_logging_or_create_files(tmp_path: Path) -> None:
    result: subprocess.CompletedProcess[str] = subprocess.run(
        [
            sys.executable,
            "-c",
            "import logging\n"
            "from tcc_phishing.logging_utils import get_logger\n"
            "\n"
            "get_logger('example')\n"
            "assert not logging.getLogger('tcc_phishing').handlers\n",
        ],
        cwd=tmp_path,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        check=True,
    )

    assert result.stdout == result.stderr == ""
    assert not (tmp_path / "logs").exists()


def test_cli_keeps_json_stdout_separate_from_logs(tmp_path: Path) -> None:
    # O demo é criado fora do projeto. O comando prepare lê apenas dados
    # sintéticos e comprova a separação dos streams em um processo independente.
    import yaml

    environment: dict[str, str] = dict(os.environ, PYTHONIOENCODING="utf-8")
    raw_path: Path = tmp_path / "raw"
    created: subprocess.CompletedProcess[str] = subprocess.run(
        [
            sys.executable,
            str(PROJECT_ROOT / "scripts/create_demo_data.py"),
            "--output",
            str(raw_path),
        ],
        cwd=tmp_path,
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    config: dict = yaml.safe_load(
        (PROJECT_ROOT / "configs/demo.yaml").read_text(encoding="utf-8")
    )
    config["sources"][0]["path"] = str(raw_path / "phishing")
    config["sources"][1]["path"] = str(raw_path / "legitimate")
    config["output"] = str(tmp_path / "corpus.csv")
    config_path: Path = tmp_path / "config.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")

    result: subprocess.CompletedProcess[str] = subprocess.run(
        [sys.executable, "-m", "tcc_phishing", "prepare", "--config", str(config_path)],
        cwd=tmp_path,
        env=environment,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    report: dict = json.loads(result.stdout)
    contents: str = (tmp_path / "logs/tcc_phishing.log").read_text(encoding="utf-8")
    assert report["rows"] == 36
    assert "INFO |" in created.stderr and "INFO |" in result.stderr
    assert "cli.py:" in contents and "prepare.py:" in contents
    assert "Comando prepare concluído" in contents
    assert "Nossa reunião será" not in contents
    assert "Confirme sua senha" not in contents


def test_cli_failure_preserves_exit_code_without_recording_private_error(
    tmp_path: Path,
) -> None:
    private_value: str = "PRIVATE_MAIL_BODY_SENTINEL"
    code: str = f"""from tcc_phishing import cli


def fail(args: object) -> None:
    raise ValueError({private_value!r})


cli.command_train = fail
cli.main(['--verbose', 'train', '--data', 'unused', '--model', 'nb', '--output', 'unused'])
"""
    result: subprocess.CompletedProcess[str] = subprocess.run(
        [sys.executable, "-c", code],
        cwd=tmp_path,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    contents: str = (tmp_path / "logs/tcc_phishing.log").read_text(encoding="utf-8")
    assert result.returncode == 1
    assert result.stdout == ""
    assert private_value in result.stderr
    assert private_value not in contents
    assert "ERROR |" in contents and "ValueError" in contents
