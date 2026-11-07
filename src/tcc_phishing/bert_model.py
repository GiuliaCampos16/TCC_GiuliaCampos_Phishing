"""Treinamento e inferência opcionais com BERTimbau.

As importações pesadas ficam dentro das funções, permitindo que o restante do
projeto funcione em computadores sem PyTorch/Transformers.
"""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


if TYPE_CHECKING:
    import types

import inspect
import json
from logging import Logger
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

from .logging_utils import get_logger, warn_before_overwrite

LOGGER: Logger = get_logger(__name__)


DEFAULT_BERT_MODEL: str = "neuralmind/bert-base-portuguese-cased"


def _imports() -> dict[str, Any]:
    error: BaseException
    try:
        import torch
        from datasets import Dataset
        from transformers import (
            AutoModelForSequenceClassification,
            AutoTokenizer,
            DataCollatorWithPadding,
            EarlyStoppingCallback,
            Trainer,
            TrainingArguments,
        )
    except ImportError as error:
        raise RuntimeError(
            'Instale as dependências com: pip install -e ".[bert]"'
        ) from error

    return {
        "torch": torch,
        "Dataset": Dataset,
        "AutoModel": AutoModelForSequenceClassification,
        "AutoTokenizer": AutoTokenizer,
        "DataCollator": DataCollatorWithPadding,
        "EarlyStopping": EarlyStoppingCallback,
        "Trainer": Trainer,
        "TrainingArguments": TrainingArguments,
    }


def train_bert(
    data_path: str | Path,
    output_directory: str | Path,
    model_name: str = DEFAULT_BERT_MODEL,
    seed: int = 42,
    epochs: int = 3,
    batch_size: int = 8,
    gradient_accumulation_steps: int = 2,
    max_length: int = 512,
) -> dict:
    LOGGER.info("Iniciando fine-tuning do BERTimbau.")
    modules: dict[str, Any] = _imports()
    frame: pd.DataFrame = pd.read_csv(data_path)
    train_frame: pd.DataFrame = (
        frame[frame["split"] == "train"][["text", "label"]]
        .dropna()
        .reset_index(drop=True)
    )
    validation_frame: pd.DataFrame = (
        frame[frame["split"] == "validation"][["text", "label"]]
        .dropna()
        .reset_index(drop=True)
    )
    if train_frame.empty or validation_frame.empty:
        raise ValueError("Treinamento e validação precisam conter mensagens.")

    tokenizer: Any = modules["AutoTokenizer"].from_pretrained(model_name)
    model: Any = modules["AutoModel"].from_pretrained(model_name, num_labels=2)
    train_dataset: Any = modules["Dataset"].from_pandas(
        train_frame, preserve_index=False
    )
    validation_dataset: Any = modules["Dataset"].from_pandas(
        validation_frame, preserve_index=False
    )

    train_dataset, validation_dataset = _tokenize_datasets(
        tokenizer, train_dataset, validation_dataset, max_length
    )

    output: Path = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    training_args: Any = _training_arguments(
        modules, output, seed, epochs, batch_size, gradient_accumulation_steps
    )

    trainer: Any = _create_trainer(
        modules, model, tokenizer, train_dataset, validation_dataset, training_args
    )
    LOGGER.debug(
        "BERT: %s treino; %s validação; %s épocas.",
        len(train_frame),
        len(validation_frame),
        epochs,
    )
    trainer.train()
    warn_before_overwrite(output / "tcc_model.json", LOGGER)
    trainer.save_model(str(output))
    tokenizer.save_pretrained(str(output))
    manifest: dict[str, object] = {
        "kind": "bert",
        "base_model": model_name,
        "positive_label": 1,
        "max_length": max_length,
        "seed": seed,
    }
    (output / "tcc_model.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    LOGGER.info("BERTimbau salvo em %s.", output)
    return manifest


def predict_bert_frame(
    model_directory: str | Path, frame: pd.DataFrame, batch_size: int = 16
) -> pd.DataFrame:
    LOGGER.info("Iniciando inferência BERTimbau: %s mensagens.", len(frame))
    modules: dict[str, Any] = _imports()
    torch: Any = modules["torch"]
    tokenizer: Any = modules["AutoTokenizer"].from_pretrained(model_directory)
    model: Any = modules["AutoModel"].from_pretrained(model_directory)
    device_name: str = "cpu"
    if torch.cuda.is_available():
        device_name = "cuda"

    device: Any = torch.device(device_name)
    LOGGER.debug(
        "Inferência BERT no dispositivo %s; batch_size=%s.", device_name, batch_size
    )
    model.to(device)
    model.eval()
    probabilities: list[float] = []
    texts: list[str] = frame["text"].fillna("").tolist()
    with torch.inference_mode():
        start: int
        for start in range(0, len(texts), batch_size):
            encoded: Any = tokenizer(
                texts[start : start + batch_size],
                truncation=True,
                padding=True,
                max_length=512,
                return_tensors="pt",
            ).to(device)
            logits: Any = model(**encoded).logits
            probabilities.extend(
                torch.softmax(logits, dim=-1)[:, 1].detach().cpu().tolist()
            )

    output: pd.DataFrame = frame.copy()
    output["probability_phishing"] = probabilities
    output["prediction"] = (output["probability_phishing"] >= 0.5).astype(int)
    LOGGER.info("Inferência BERTimbau concluída: %s mensagens.", len(output))
    return output


def _tokenize_datasets(
    tokenizer: Any, train_dataset: Any, validation_dataset: Any, max_length: int
) -> tuple[Any, Any]:
    """Fronteira dinâmica Hugging Face; conserva o truncamento usado no treino."""

    def tokenize(batch: dict[str, Any]) -> Any:
        return tokenizer(batch["text"], truncation=True, max_length=max_length)

    train_dataset = train_dataset.map(tokenize, batched=True, remove_columns=["text"])
    validation_dataset = validation_dataset.map(
        tokenize, batched=True, remove_columns=["text"]
    )

    return train_dataset, validation_dataset


def _training_arguments(
    modules: dict[str, Any],
    output: Path,
    seed: int,
    epochs: int,
    batch_size: int,
    gradient_accumulation_steps: int,
) -> Any:
    """Adapta nomes de parâmetros às versões suportadas do Transformers."""
    argument_parameters: types.MappingProxyType[str, inspect.Parameter] = (
        inspect.signature(modules["TrainingArguments"].__init__).parameters
    )
    arguments: dict[str, object] = {
        "output_dir": str(output),
        "num_train_epochs": epochs,
        "per_device_train_batch_size": batch_size,
        "per_device_eval_batch_size": batch_size * 2,
        "gradient_accumulation_steps": gradient_accumulation_steps,
        "learning_rate": 2e-5,
        "weight_decay": 0.01,
        "warmup_ratio": 0.1,
        "save_strategy": "epoch",
        "logging_strategy": "steps",
        "logging_steps": 25,
        "load_best_model_at_end": True,
        "metric_for_best_model": "f1_phishing",
        "greater_is_better": True,
        "seed": seed,
        "data_seed": seed,
        "report_to": "none",
        "fp16": bool(modules["torch"].cuda.is_available()),
    }
    evaluation_key: str = "evaluation_strategy"
    if "eval_strategy" in argument_parameters:
        evaluation_key = "eval_strategy"

    arguments[evaluation_key] = "epoch"
    training_args: Any = modules["TrainingArguments"](**arguments)

    return training_args


def _create_trainer(
    modules: dict[str, Any],
    model: Any,
    tokenizer: Any,
    train_dataset: Any,
    validation_dataset: Any,
    training_args: Any,
) -> Any:
    """Configura métricas/early stopping sem antecipar importações opcionais."""

    def compute_metrics(prediction: Any) -> dict[str, float]:
        labels: np.ndarray = prediction.label_ids
        predicted: np.ndarray = np.argmax(prediction.predictions, axis=1)
        return {
            "precision_phishing": precision_score(
                labels, predicted, pos_label=1, zero_division=0
            ),
            "recall_phishing": recall_score(
                labels, predicted, pos_label=1, zero_division=0
            ),
            "f1_phishing": f1_score(labels, predicted, pos_label=1, zero_division=0),
            "accuracy": accuracy_score(labels, predicted),
        }

    trainer_kwargs: dict[str, Any] = {
        "model": model,
        "args": training_args,
        "train_dataset": train_dataset,
        "eval_dataset": validation_dataset,
        "data_collator": modules["DataCollator"](tokenizer=tokenizer),
        "compute_metrics": compute_metrics,
        "callbacks": [modules["EarlyStopping"](early_stopping_patience=1)],
    }
    trainer_parameters: types.MappingProxyType[str, inspect.Parameter] = (
        inspect.signature(modules["Trainer"].__init__).parameters
    )
    if "processing_class" in trainer_parameters:
        trainer_kwargs["processing_class"] = tokenizer
    else:
        trainer_kwargs["tokenizer"] = tokenizer

    trainer: Any = modules["Trainer"](**trainer_kwargs)
    return trainer
