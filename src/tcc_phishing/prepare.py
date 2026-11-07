"""Construção reproduzível do corpus experimental."""

from __future__ import annotations

import csv
import hashlib
import random
from logging import Logger
from pathlib import Path
from typing import Any, Iterator

import pandas as pd
import yaml
from langdetect import DetectorFactory, detect_langs
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

from .anonymize import anonymize_text, normalize_for_deduplication
from .email_parser import ParsedEmail, iter_mbox, parse_eml
from .features import extract_technical_features
from .logging_utils import get_logger
from .patterns import detect_patterns


LOGGER: Logger = get_logger(__name__)
DetectorFactory.seed = 42


def load_config(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def language_score(text: str, expected: str = "pt") -> tuple[str, float]:
    """Retorna o idioma mais provável e a probabilidade estimada pelo langdetect."""

    sample = (text or "")[:20_000]
    if len(sample.split()) < 4:
        return "unknown", 0.0
    try:
        candidates = detect_langs(sample)
    except Exception:
        return "unknown", 0.0
    if not candidates:
        return "unknown", 0.0
    best = candidates[0]
    expected_probability = next((item.prob for item in candidates if item.lang == expected), 0.0)
    return best.lang, float(expected_probability)


def _record_from_parsed(parsed: ParsedEmail, source: dict[str, Any], source_file: str) -> dict[str, Any]:
    features = extract_technical_features(parsed)
    subject = anonymize_text(parsed.subject, parsed.known_names)
    body = anonymize_text(parsed.body_text, parsed.known_names)
    text = f"{subject}\n{body}".strip()
    digest = hashlib.sha256(f"{source['name']}\0{parsed.message_id_hash}\0{text[:500]}".encode("utf-8")).hexdigest()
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
    for eml_path in sorted(path.rglob("*.eml")):
        try:
            yield _record_from_parsed(parse_eml(eml_path), source, eml_path.name)
        except Exception as error:
            LOGGER.warning("Falha ao ler %s (%s).", eml_path, type(error).__name__)


def _iter_mbox_file(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]:
    try:
        for index, parsed in enumerate(iter_mbox(path)):
            yield _record_from_parsed(parsed, source, f"{path.name}#{index}")
    except Exception as error:
        LOGGER.warning("Falha ao ler mbox %s (%s).", path, type(error).__name__)


def _iter_text_file(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]:
    # Arquivos mensais de Mailman usam formato mbox mesmo quando terminam em .txt.
    with path.open("rb") as handle:
        prefix = handle.read(256)
    if prefix.startswith(b"From "):
        yield from _iter_mbox_file(path, source)
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    parsed = ParsedEmail(subject=path.stem, body_text=text)
    yield _record_from_parsed(parsed, source, path.name)


def _iter_csv(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]:
    data = pd.read_csv(path)
    body_column = source.get("text_column", "text")
    subject_column = source.get("subject_column", "subject")
    date_column = source.get("date_column", "date")
    id_column = source.get("id_column")
    if body_column not in data.columns:
        raise ValueError(f"A coluna de texto '{body_column}' não existe em {path}")
    for index, row in data.iterrows():
        source_id = str(row.get(id_column, "") or "") if id_column else f"{path.name}:{index}"
        parsed = ParsedEmail(
            subject=str(row.get(subject_column, "") or ""),
            body_text=str(row.get(body_column, "") or ""),
            date=str(row.get(date_column, "") or ""),
            message_id_hash=hashlib.sha256(source_id.encode()).hexdigest(),
        )
        record = _record_from_parsed(parsed, source, f"{path.name}#{index}")
        # Fontes textuais (como o catálogo da RNP) não possuem o e-mail bruto.
        # Zero significaria "atributo observado e ausente"; NaN registra corretamente
        # que o atributo não pôde ser observado.
        for key in [column for column in record if column.startswith("tech_")]:
            record[key] = float("nan")
        yield record


def iter_source(source: dict[str, Any]) -> Iterator[dict[str, Any]]:
    path = Path(source["path"])
    if not path.exists():
        LOGGER.warning("Fonte ausente; ignorando: %s", path)
        return
    source_format = source.get("format", "auto")
    if source_format == "eml_dir":
        yield from _iter_eml_directory(path, source)
        return
    if source_format == "csv":
        yield from _iter_csv(path, source)
        return

    candidates = sorted(path.rglob("*")) if path.is_dir() else [path]
    for candidate in candidates:
        if not candidate.is_file():
            continue
        suffix = candidate.suffix.lower()
        if suffix == ".eml":
            try:
                yield _record_from_parsed(parse_eml(candidate), source, candidate.name)
            except Exception as error:
                LOGGER.warning("Falha ao ler %s (%s).", candidate, type(error).__name__)
        elif suffix in {".mbox", ".txt"}:
            yield from _iter_text_file(candidate, source)
        elif suffix == ".csv":
            yield from _iter_csv(candidate, source)


class _UnionFind:
    def __init__(self, size: int) -> None:
        self.parent = list(range(size))

    def find(self, item: int) -> int:
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def union(self, left: int, right: int) -> None:
        left_root, right_root = self.find(left), self.find(right)
        if left_root != right_root:
            self.parent[right_root] = left_root


def assign_campaigns(frame: pd.DataFrame, threshold: float = 0.90) -> pd.Series:
    """Agrupa templates semelhantes por cosseno de TF-IDF de caracteres."""

    if frame.empty:
        return pd.Series(dtype="object", index=frame.index)
    normalized = frame["text"].fillna("").map(normalize_for_deduplication)
    if len(frame) == 1:
        return pd.Series([f"campaign-{frame.iloc[0]['label']}-0"], index=frame.index)
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=1, max_features=50_000)
    matrix = vectorizer.fit_transform(normalized)
    neighbors = NearestNeighbors(metric="cosine", radius=max(0.0, 1.0 - threshold), n_jobs=-1)
    neighbors.fit(matrix)
    graph = neighbors.radius_neighbors_graph(matrix, mode="connectivity")
    union = _UnionFind(len(frame))
    rows, columns = graph.nonzero()
    for left, right in zip(rows.tolist(), columns.tolist()):
        if left != right and int(frame.iloc[left]["label"]) == int(frame.iloc[right]["label"]):
            union.union(left, right)
    roots: dict[tuple[int, int], str] = {}
    campaigns: list[str] = []
    for position in range(len(frame)):
        key = (int(frame.iloc[position]["label"]), union.find(position))
        roots.setdefault(key, f"campaign-{key[0]}-{len(roots):05d}")
        campaigns.append(roots[key])
    return pd.Series(campaigns, index=frame.index)


def grouped_split(
    frame: pd.DataFrame,
    ratios: dict[str, float],
    seed: int,
) -> pd.Series:
    """Separa campanhas inteiras e aproxima a proporção por classe."""

    assignments = pd.Series(index=frame.index, dtype="object")
    rng = random.Random(seed)
    names = ["train", "validation", "test"]
    for label, label_frame in frame.groupby("label"):
        groups = [(name, list(indices)) for name, indices in label_frame.groupby("campaign_id").groups.items()]
        rng.shuffle(groups)
        groups.sort(key=lambda item: len(item[1]), reverse=True)
        targets = {name: ratios[name] * len(label_frame) for name in names}
        counts = {name: 0 for name in names}
        for _, indices in groups:
            destination = min(names, key=lambda name: counts[name] / max(targets[name], 1.0))
            assignments.loc[indices] = destination
            counts[destination] += len(indices)
    return assignments


def prepare_corpus(config_path: str | Path, output: str | Path | None = None) -> pd.DataFrame:
    LOGGER.info("Iniciando preparação do corpus.")
    config = load_config(config_path)
    seed = int(config.get("seed", 42))
    ratios = config["split"]
    if set(ratios) != {"train", "validation", "test"} or abs(sum(ratios.values()) - 1.0) > 1e-9:
        raise ValueError("As proporções de train/validation/test devem existir e somar 1,0.")
    DetectorFactory.seed = seed
    records = [record for source in config["sources"] for record in iter_source(source)]
    if not records:
        raise RuntimeError("Nenhuma mensagem foi encontrada. Confira os caminhos em configs/default.yaml.")

    LOGGER.info("Leitura concluída: %s registros antes dos filtros.", len(records))
    frame = pd.DataFrame(records)
    frame = frame[frame["text"].fillna("").str.len() >= 30].copy()
    language_results = frame["text"].map(lambda text: language_score(text, config.get("language", "pt")))
    frame["detected_language"] = language_results.map(lambda item: item[0])
    frame["language_confidence"] = language_results.map(lambda item: item[1])
    frame = frame[
        (frame["detected_language"] == config.get("language", "pt"))
        & (frame["language_confidence"] >= float(config.get("language_min_confidence", 0.80)))
    ].copy()

    frame["dedup_text"] = frame["text"].map(normalize_for_deduplication)
    frame["exact_hash"] = frame["dedup_text"].map(lambda value: hashlib.sha256(value.encode()).hexdigest())
    frame = frame.drop_duplicates(subset=["label", "exact_hash"], keep="first").reset_index(drop=True)

    LOGGER.info("Após idioma e deduplicação exata: %s registros.", len(frame))
    main = frame[frame["source_role"] == "main"].copy()
    external = frame[frame["source_role"] == "external"].copy()
    if set(main["label"].astype(int).unique()) != {0, 1}:
        raise ValueError("As fontes principais precisam conter as classes legítimo (0) e phishing (1).")
    maximum = int(config.get("max_per_class", 1000))
    selected_main = []
    for _, group in main.groupby("label"):
        selected_main.append(group.sample(n=min(len(group), maximum), random_state=seed))
    main = pd.concat(selected_main, ignore_index=True) if selected_main else main

    main["campaign_id"] = assign_campaigns(main, float(config.get("near_duplicate_threshold", 0.90)))
    main["split"] = grouped_split(main, ratios, seed)
    external["campaign_id"] = assign_campaigns(external, float(config.get("near_duplicate_threshold", 0.90)))
    external["split"] = "external"

    result = pd.concat([main, external], ignore_index=True)
    # Campos auxiliares de deduplicação não são necessários para os modelos.
    result = result.drop(columns=["dedup_text"], errors="ignore")
    output_path = Path(output or config.get("output", "data/processed/corpus.csv"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False, quoting=csv.QUOTE_MINIMAL)

    minimum = int(config.get("minimum_per_class", 300))
    counts = main["label"].value_counts().to_dict()
    for label in (0, 1):
        if counts.get(label, 0) < minimum:
            LOGGER.warning("A classe %s possui %s mensagens; meta metodológica: %s.", label, counts.get(label, 0), minimum)
    LOGGER.info("Corpus salvo em %s (%s mensagens).", output_path, len(result))
    return result
