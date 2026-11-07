"""Logging do projeto: console e arquivo, sem configurar nada durante o import.

Os entrypoints chamam ``setup_logging``; os módulos apenas obtêm seu logger.
Assim, importar uma função em outro programa não cria arquivos nem handlers.
"""

from __future__ import annotations

import logging
import sys
from collections.abc import Callable
from pathlib import Path

LOGGER_NAME: str = "tcc_phishing"
LOG_FORMAT: str = "%(levelname)s | %(name)s | %(filename)s:%(lineno)d | %(message)s"


class _ProjectHandler:
    """Marca os handlers pertencentes a esta biblioteca para removê-los com segurança."""


class _ConsoleHandler(logging.StreamHandler, _ProjectHandler):
    """Handler do console, distinguível dos handlers instalados pelo chamador."""


class _FileHandler(logging.FileHandler, _ProjectHandler):
    """Handler do arquivo, distinguível dos handlers instalados pelo chamador."""


def get_logger(name: str) -> logging.Logger:
    """Obtém um logger do projeto, inclusive para scripts executados como __main__."""

    logger_name: str = name
    if name != LOGGER_NAME and not name.startswith(f"{LOGGER_NAME}."):
        logger_name = f"{LOGGER_NAME}.{name}"

    return logging.getLogger(logger_name)


def setup_logging(
    log_file: str | Path = "logs/tcc_phishing.log",
    *,
    verbose: bool = False,
) -> None:
    """Configura os handlers próprios; chamadas repetidas não duplicam registros.

    O caminho relativo é resolvido a partir do diretório de execução. Se não for
    possível abrir o arquivo, o diagnóstico continua disponível no console.
    """

    logger: logging.Logger = logging.getLogger(LOGGER_NAME)
    level: int = logging.INFO
    if verbose:
        level = logging.DEBUG

    formatter: logging.Formatter = logging.Formatter(LOG_FORMAT)
    handler: logging.Handler

    # O Streamlit executa o arquivo novamente a cada interação. Fechar apenas
    # nossos handlers evita tanto duplicatas quanto arquivos abertos sem uso.
    for handler in list(logger.handlers):
        if isinstance(handler, _ProjectHandler):
            logger.removeHandler(handler)
            handler.close()

    logger.setLevel(level)
    logger.propagate = False

    console_handler: _ConsoleHandler = _ConsoleHandler(sys.stderr)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)
    logger.addHandler(console_handler)

    # Um problema no disco não deve impedir a classificação ou o treinamento.
    log_path: Path = Path(log_file)
    file_handler: _FileHandler
    error: OSError | ValueError
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = _FileHandler(log_path, mode="a", encoding="utf-8")
    except (OSError, ValueError) as error:
        logger.warning(
            "Não foi possível abrir o arquivo de log (%s); usando somente o console.",
            type(error).__name__,
        )
        return

    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)
    logger.addHandler(file_handler)


def warn_before_overwrite(path: str | Path, logger: logging.Logger) -> None:
    """Avisa sobre substituição de uma saída sem alterar o fluxo autorizado."""

    target: Path = Path(path)
    if target.exists():
        logger.warning("A saída existente será sobrescrita: %s", target, stacklevel=2)


def run_logged_script(operation: Callable[[], None], logger: logging.Logger) -> None:
    """Executa um script e preserva suas exceções e códigos de saída originais."""

    setup_logging()
    logger.info("Iniciando script %s.", logger.name, stacklevel=2)
    error: BaseException

    try:
        operation()
    except KeyboardInterrupt:
        logger.warning("Script interrompido pelo usuário.", stacklevel=2)
        raise
    except SystemExit as error:
        if error.code:
            logger.error("Script encerrado por validação.", stacklevel=2)

        raise
    except Exception as error:
        logger.error("Falha no script (%s).", type(error).__name__, stacklevel=2)
        raise
    else:
        logger.info("Script %s concluído.", logger.name, stacklevel=2)
