"""Baixa somente os arquivos públicos necessários ao estudo.

O script não abre URLs encontradas dentro dos e-mails e não extrai anexos MIME.
Revise as licenças e políticas das fontes antes da execução. Exemplos:

    python scripts/download_public_data.py phishing-pot
    python scripts/download_public_data.py ubuntu-br --years 2023 2024
    python scripts/download_public_data.py debian-portuguese --years 2023 2024
"""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


if TYPE_CHECKING:
    import typing

import argparse
import gzip
import io
import shutil
import urllib.error
import urllib.request
import zipfile
from logging import Logger
from pathlib import Path

from tcc_phishing.logging_utils import (
    get_logger,
    run_logged_script,
    warn_before_overwrite,
)

LOGGER: Logger = get_logger("scripts.download_public_data")


MONTHS: list[str] = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]
USER_AGENT: str = "UERJ-TCC-phishing-research/0.1 (academic dataset acquisition)"


def download(url: str) -> bytes:
    request: urllib.request.Request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT}
    )
    response: Any
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def safe_target(root: Path, relative: str) -> Path:
    root = root.resolve()
    target: Path = (root / relative).resolve()
    if root != target and root not in target.parents:
        raise ValueError(f"Caminho fora do diretório de destino: {relative}")

    return target


def fetch_phishing_pot(output: Path) -> None:
    url: str = "https://codeload.github.com/rf-peixoto/phishing_pot/zip/refs/heads/main"
    archive: zipfile.ZipFile = zipfile.ZipFile(io.BytesIO(download(url)))
    destination: Path = safe_target(output, "phishing_pot/email")
    destination.mkdir(parents=True, exist_ok=True)
    count: int = 0
    member: zipfile.ZipInfo
    for member in archive.infolist():
        normalized: str = member.filename.replace("\\", "/")
        if "/email/" not in normalized or not normalized.lower().endswith(".eml"):
            continue

        target: Path = safe_target(destination, Path(normalized).name)
        warn_before_overwrite(target, LOGGER)
        sink: Any
        source: typing.IO[bytes]
        with archive.open(member) as source, target.open("wb") as sink:
            shutil.copyfileobj(source, sink)

        count += 1

    LOGGER.info("Download Phishing Pot concluído: %s arquivos EML.", count)
    print(f"Phishing Pot: {count} arquivos .eml em {destination}")


def _fetch_monthly(url: str, target: Path) -> bool:
    error: BaseException
    try:
        compressed: bytes = download(url)
    except urllib.error.HTTPError as error:
        LOGGER.warning("Falha HTTP ao baixar arquivo mensal (status %s).", error.code)
        if error.code == 404:
            return False

        raise

    target.parent.mkdir(parents=True, exist_ok=True)
    warn_before_overwrite(target, LOGGER)
    target.write_bytes(gzip.decompress(compressed))
    return True


def fetch_ubuntu(output: Path, years: list[int]) -> None:
    destination: Path = safe_target(output, "ubuntu-br")
    count: int = 0
    year: int
    for year in years:
        month: str
        for month in MONTHS:
            url: str = (
                f"https://lists.ubuntu.com/archives/ubuntu-br/{year}-{month}.txt.gz"
            )
            target: Path = safe_target(destination, f"ubuntu-br-{year}-{month}.mbox")
            if _fetch_monthly(url, target):
                count += 1
                LOGGER.info("Arquivo público baixado: %s", url)

    LOGGER.info("Download Ubuntu-BR concluído: %s arquivos mensais.", count)
    print(f"Ubuntu-BR: {count} arquivos mensais em {destination}")


def fetch_debian(output: Path, years: list[int]) -> None:
    destination: Path = safe_target(output, "debian-user-portuguese")
    count: int = 0
    year: int
    for year in years:
        month: int
        for month in range(1, 13):
            url: str = (
                f"https://lists.debian.org/debian-user-portuguese/{year}/{month:02d}/mbox.gz"
            )
            target: Path = safe_target(
                destination, f"debian-pt-{year}-{month:02d}.mbox"
            )
            if _fetch_monthly(url, target):
                count += 1
                LOGGER.info("Arquivo público baixado: %s", url)

    LOGGER.info("Download Debian concluído: %s arquivos mensais.", count)
    print(f"Debian em português: {count} arquivos mensais em {destination}")


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "dataset", choices=["phishing-pot", "ubuntu-br", "debian-portuguese"]
    )
    parser.add_argument("--output", type=Path, default=Path("data/raw"))
    parser.add_argument("--years", nargs="+", type=int, default=[2023, 2024, 2025])
    args: argparse.Namespace = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.dataset == "phishing-pot":
        fetch_phishing_pot(args.output)
    elif args.dataset == "ubuntu-br":
        fetch_ubuntu(args.output, args.years)
    else:
        fetch_debian(args.output, args.years)


if __name__ == "__main__":
    run_logged_script(main, LOGGER)
