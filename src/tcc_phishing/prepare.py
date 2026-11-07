"""Construção reproduzível do corpus experimental."""

from __future__ import annotations

from typing import Any, BinaryIO, Iterator, TextIO

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import csv
import hashlib
import random
from logging import Logger
from pathlib import Path

import pandas as pd
import yaml
from langdetect import DetectorFactory, detect_langs
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

from .anonymize import anonymize_text, normalize_for_deduplication
from .email_parser import ParsedEmail, iter_mbox, parse_eml
from .features import extract_technical_features
from .logging_utils import get_logger, warn_before_overwrite
from .patterns import detect_patterns

LOGGER: Logger = get_logger(__name__)
DetectorFactory.seed = 42


def load_config(path: str | Path) -> dict[str, Any]:
    handle: TextIO
    with Path(path).open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def language_score(text: str, expected: str = "pt") -> tuple[str, float]:
    """Retorna o idioma mais provável e a probabilidade estimada pelo langdetect."""

    sample: str = (text or "")[:20_000]
    if len(sample.split()) < 4:
        return "unknown", 0.0

    try:
        candidates: Any = detect_langs(sample)
    except Exception:
        return "unknown", 0.0

    if not candidates:
        return "unknown", 0.0

    best: Any = candidates[0]
    expected_probability: float = 0.0
    item: Any
    for item in candidates:
        if item.lang == expected:
            expected_probability = item.prob
            break

    return best.lang, float(expected_probability)


def _record_from_parsed(
    parsed: ParsedEmail, source: dict[str, Any], source_file: str
) -> dict[str, Any]:
    features: dict[str, float] = extract_technical_features(parsed)
    subject: str = anonymize_text(parsed.subject, parsed.known_names)
    body: str = anonymize_text(parsed.body_text, parsed.known_names)
    text: str = f"{subject}\n{body}".strip()
    digest: str = hashlib.sha256(
        f"{source['name']}\0{parsed.message_id_hash}\0{text[:500]}".encode("utf-8")
    ).hexdigest()
    record: dict[str, Any] = {
        "record_id": digest,
        "label": int(source["label"]),
        "source": source["name"],
        "source_role": source.get("role", "main"),
        "source_file": source_file,
        "date": parsed.date,
        "subject": subject,
        "body_text": body,
        "text": text,
        "message_id_hash": parsed.message_id_hash,
        "license": source.get("license", "unknown"),
    }
    record.update(features)
    record.update(detect_patterns(text))
    return record


def _iter_eml_directory(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]:
    eml_path: Path
    for eml_path in sorted(path.rglob("*.eml")):
        error: BaseException
        try:
            yield _record_from_parsed(parse_eml(eml_path), source, eml_path.name)
        except Exception as error:
            LOGGER.warning("Falha ao ler %s (%s).", eml_path, type(error).__name__)


def _iter_mbox_file(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]:
    error: BaseException
    try:
        parsed: ParsedEmail
        index: int
        for index, parsed in enumerate(iter_mbox(path)):
            yield _record_from_parsed(parsed, source, f"{path.name}#{index}")
    except Exception as error:
        LOGGER.warning("Falha ao ler mbox %s (%s).", path, type(error).__name__)


def _iter_text_file(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]:
    # Arquivos mensais de Mailman usam formato mbox mesmo quando terminam em .txt.
    handle: BinaryIO
    with path.open("rb") as handle:
        prefix: bytes = handle.read(256)

    if prefix.startswith(b"From "):
        yield from _iter_mbox_file(path, source)
        return

    text: str = path.read_text(encoding="utf-8", errors="replace")
    parsed: ParsedEmail = ParsedEmail(subject=path.stem, body_text=text)
    yield _record_from_parsed(parsed, source, path.name)


def _iter_csv(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]:
    data: pd.DataFrame = pd.read_csv(path)
    body_column: str = source.get("text_column", "text")
    subject_column: str = source.get("subject_column", "subject")
    date_column: str = source.get("date_column", "date")
    id_column: str | None = source.get("id_column")
    if body_column not in data.columns:
        raise ValueError(f"A coluna de texto '{body_column}' não existe em {path}")

    row: pd.Series
    index: Any
    for index, row in data.iterrows():
        source_id: str
        if id_column:
            source_id = str(row.get(id_column, "") or "")
        else:
            source_id = f"{path.name}:{index}"

        parsed: ParsedEmail = ParsedEmail(
            subject=str(row.get(subject_column, "") or ""),
            body_text=str(row.get(body_column, "") or ""),
            date=str(row.get(date_column, "") or ""),
            message_id_hash=hashlib.sha256(source_id.encode()).hexdigest(),
        )
        record: dict[str, Any] = _record_from_parsed(
            parsed, source, f"{path.name}#{index}"
        )
        # Fontes textuais (como o catálogo da RNP) não possuem o e-mail bruto.
        # Zero significaria "atributo observado e ausente"; NaN registra corretamente
        # que o atributo não pôde ser observado.
        key: str
        for key in record:
            if key.startswith("tech_"):
                record[key] = float("nan")

        yield record


def iter_source(source: dict[str, Any]) -> Iterator[dict[str, Any]]:
    path: Path = Path(source["path"])
    if not path.exists():
        LOGGER.warning("Fonte ausente; ignorando: %s", path)
        return

    source_format: str = source.get("format", "auto")
    if source_format == "eml_dir":
        yield from _iter_eml_directory(path, source)
        return

    if source_format == "csv":
        yield from _iter_csv(path, source)
        return

    candidates: list[Path]
    if path.is_dir():
        candidates = sorted(path.rglob("*"))
    else:
        candidates = [path]

    candidate: Path
    for candidate in candidates:
        if not candidate.is_file():
            continue

        suffix: str = candidate.suffix.lower()
        if suffix == ".eml":
            error: BaseException
            try:
                yield _record_from_parsed(parse_eml(candidate), source, candidate.name)
            except Exception as error:
                LOGGER.warning("Falha ao ler %s (%s).", candidate, type(error).__name__)
        elif suffix in {".mbox", ".txt"}:
            yield from _iter_text_file(candidate, source)
        elif suffix == ".csv":
            yield from _iter_csv(candidate, source)


class _UnionFind:
    """Representa componentes conectados das mensagens de uma campanha."""

    def __init__(self, size: int) -> None:
        self.parent: list[int] = list(range(size))

    def find(self, item: int) -> int:
        # Comprimir o caminho até o representante acelera consultas seguintes.
        # A escolha dos representantes permanece igual para preservar os IDs.
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]

        return item

    def union(self, left: int, right: int) -> None:
        right_root: int
        left_root: int
        left_root, right_root = self.find(left), self.find(right)
        if left_root != right_root:
            self.parent[right_root] = left_root


def assign_campaigns(frame: pd.DataFrame, threshold: float = 0.90) -> pd.Series:
    """Agrupa templates semelhantes por cosseno de TF-IDF de caracteres."""

    if frame.empty:
        return pd.Series(dtype="object", index=frame.index)

    normalized: pd.Series = frame["text"].fillna("").map(normalize_for_deduplication)
    if len(frame) == 1:
        return pd.Series([f"campaign-{frame.iloc[0]['label']}-0"], index=frame.index)

    vectorizer: TfidfVectorizer = TfidfVectorizer(
        analyzer="char_wb", ngram_range=(3, 5), min_df=1, max_features=50_000
    )
    matrix: Any = vectorizer.fit_transform(normalized)
    # A distância cosseno é 1 - similaridade: o raio implementa o limiar do YAML.
    neighbors: NearestNeighbors = NearestNeighbors(
        metric="cosine", radius=max(0.0, 1.0 - threshold), n_jobs=-1
    )
    neighbors.fit(matrix)
    graph: Any = neighbors.radius_neighbors_graph(matrix, mode="connectivity")
    union: _UnionFind = _UnionFind(len(frame))
    columns: Any
    rows: Any
    rows, columns = graph.nonzero()
    right: int
    left: int
    for left, right in zip(rows.tolist(), columns.tolist()):
        if left != right and int(frame.iloc[left]["label"]) == int(
            frame.iloc[right]["label"]
        ):
            union.union(left, right)

    roots: dict[tuple[int, int], str] = {}
    campaigns: list[str] = []
    position: int
    for position in range(len(frame)):
        key: tuple[int, int] = (
            int(frame.iloc[position]["label"]),
            union.find(position),
        )
        roots.setdefault(key, f"campaign-{key[0]}-{len(roots):05d}")
        campaigns.append(roots[key])

    return pd.Series(campaigns, index=frame.index)


def grouped_split(
    frame: pd.DataFrame,
    ratios: dict[str, float],
    seed: int,
) -> pd.Series:
    """Distribui campanhas inteiras, sem alterar a ordem das decisões aleatórias."""

    assignments: pd.Series = pd.Series(index=frame.index, dtype="object")
    rng: random.Random = random.Random(seed)
    names: list[str] = ["train", "validation", "test"]
    label: Any
    label_frame: pd.DataFrame
    campaign: Any
    indices: list[Any]
    destination: str

    for label, label_frame in frame.groupby("label"):
        groups: list[tuple[Any, list[Any]]] = []
        group_indices: pd.Index
        for campaign, group_indices in label_frame.groupby(
            "campaign_id"
        ).groups.items():
            groups.append((campaign, list(group_indices)))

        # O embaralhamento vem antes da ordenação estável: campanhas de mesmo
        # tamanho preservam a ordem pseudoaleatória do protocolo original.
        rng.shuffle(groups)
        groups.sort(key=_campaign_size, reverse=True)

        targets: dict[str, float] = {}
        counts: dict[str, int] = {}
        name: str
        for name in names:
            targets[name] = ratios[name] * len(label_frame)
            counts[name] = 0

        def relative_occupancy(split_name: str) -> float:
            return counts[split_name] / max(targets[split_name], 1.0)

        for campaign, indices in groups:
            destination = min(names, key=relative_occupancy)
            assignments.loc[indices] = destination
            counts[destination] += len(indices)

    return assignments


def _campaign_size(group: tuple[Any, list[Any]]) -> int:
    """Critério de ordenação nomeado para deixar o split fácil de acompanhar."""
    return len(group[1])


def _read_source_records(config: dict[str, Any]) -> list[dict[str, Any]]:
    """Mantém a ordem das fontes e contabiliza sua contribuição bruta."""

    records: list[dict[str, Any]] = []
    source: dict[str, Any]
    record: dict[str, Any]
    for source in config["sources"]:
        initial_count: int = len(records)
        for record in iter_source(source):
            records.append(record)

        LOGGER.info(
            "Fonte %s: %s registros lidos.",
            source["name"],
            len(records) - initial_count,
        )

    if not records:
        raise RuntimeError(
            "Nenhuma mensagem foi encontrada. Confira os caminhos em configs/default.yaml."
        )

    return records


def _filter_source_records(
    records: list[dict[str, Any]], config: dict[str, Any]
) -> pd.DataFrame:
    """Filtra comprimento e idioma antes da deduplicação exata por classe."""

    frame: pd.DataFrame = pd.DataFrame(records)
    frame = frame[frame["text"].fillna("").str.len() >= 30].copy()
    LOGGER.info("Após filtro de comprimento: %s registros.", len(frame))

    def detect_language(text: str) -> tuple[str, float]:
        return language_score(text, config.get("language", "pt"))

    def detected_name(result: tuple[str, float]) -> str:
        return result[0]

    def detected_confidence(result: tuple[str, float]) -> float:
        return result[1]

    language_results: pd.Series = frame["text"].map(detect_language)
    frame["detected_language"] = language_results.map(detected_name)
    frame["language_confidence"] = language_results.map(detected_confidence)
    frame = frame[
        (frame["detected_language"] == config.get("language", "pt"))
        & (
            frame["language_confidence"]
            >= float(config.get("language_min_confidence", 0.80))
        )
    ].copy()
    LOGGER.info("Após filtro de idioma: %s registros.", len(frame))

    frame["dedup_text"] = frame["text"].map(normalize_for_deduplication)
    frame["exact_hash"] = frame["dedup_text"].map(_text_hash)
    frame = frame.drop_duplicates(
        subset=["label", "exact_hash"], keep="first"
    ).reset_index(drop=True)
    LOGGER.info("Após deduplicação exata: %s registros.", len(frame))
    return frame


def _text_hash(value: str) -> str:
    """Hash do texto já normalizado; não acrescenta informação ao corpus."""
    return hashlib.sha256(value.encode()).hexdigest()


def _select_main_records(main: pd.DataFrame, maximum: int, seed: int) -> pd.DataFrame:
    """Limita cada classe com a mesma amostragem e semente usadas anteriormente."""

    selected: list[pd.DataFrame] = []
    label: Any
    group: pd.DataFrame
    for label, group in main.groupby("label"):
        selected.append(group.sample(n=min(len(group), maximum), random_state=seed))

    if selected:
        return pd.concat(selected, ignore_index=True)

    return main


def prepare_corpus(
    config_path: str | Path, output: str | Path | None = None
) -> pd.DataFrame:
    """Orquestra as etapas sem modificar fontes, seeds ou regras científicas."""

    LOGGER.info("Iniciando preparação do corpus.")
    config: dict[str, Any] = load_config(config_path)
    seed: int = int(config.get("seed", 42))
    ratios: dict[str, float] = config["split"]
    if (
        set(ratios) != {"train", "validation", "test"}
        or abs(sum(ratios.values()) - 1.0) > 1e-9
    ):
        raise ValueError(
            "As proporções de train/validation/test devem existir e somar 1,0."
        )

    DetectorFactory.seed = seed
    LOGGER.debug(
        "Preparação com seed=%s; limiar de campanha=%s.",
        seed,
        config.get("near_duplicate_threshold", 0.90),
    )
    records: list[dict[str, Any]] = _read_source_records(config)
    frame: pd.DataFrame = _filter_source_records(records, config)

    main: pd.DataFrame = frame[frame["source_role"] == "main"].copy()
    external: pd.DataFrame = frame[frame["source_role"] == "external"].copy()
    if set(main["label"].astype(int).unique()) != {0, 1}:
        raise ValueError(
            "As fontes principais precisam conter as classes legítimo (0) e phishing (1)."
        )

    main = _select_main_records(main, int(config.get("max_per_class", 1000)), seed)

    # As bases são agrupadas separadamente. Não alterar isso em uma refatoração:
    # a auditoria de similaridade entre fontes permanece pendência metodológica.
    threshold: float = float(config.get("near_duplicate_threshold", 0.90))
    main["campaign_id"] = assign_campaigns(main, threshold)
    main["split"] = grouped_split(main, ratios, seed)
    external["campaign_id"] = assign_campaigns(external, threshold)
    external["split"] = "external"

    result: pd.DataFrame = pd.concat([main, external], ignore_index=True)
    result = result.drop(columns=["dedup_text"], errors="ignore")
    output_path: Path = Path(
        output or config.get("output", "data/processed/corpus.csv")
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    warn_before_overwrite(output_path, LOGGER)
    result.to_csv(output_path, index=False, quoting=csv.QUOTE_MINIMAL)

    minimum: int = int(config.get("minimum_per_class", 300))
    counts: dict[Any, Any] = main["label"].value_counts().to_dict()
    label: int
    for label in (0, 1):
        if counts.get(label, 0) < minimum:
            LOGGER.warning(
                "A classe %s possui %s mensagens; meta metodológica: %s.",
                label,
                counts.get(label, 0),
                minimum,
            )

    LOGGER.info(
        "Corpus salvo em %s (%s mensagens; %s campanhas principais).",
        output_path,
        len(result),
        main["campaign_id"].nunique(),
    )
    return result
