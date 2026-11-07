"""Avaliação zero/few-shot com uma LLM aberta, sem fine-tuning."""

from __future__ import annotations

from typing import Any

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import json
from dataclasses import dataclass
from logging import Logger
from pathlib import Path

import pandas as pd

from .logging_utils import get_logger, warn_before_overwrite

LOGGER: Logger = get_logger(__name__)


DEFAULT_LLM_MODEL: str = "Qwen/Qwen3-4B-Instruct-2507"


SYSTEM_PROMPT: str = """Você é um classificador de segurança de e-mail.
Analise somente o conteúdo fornecido. Não acesse links e não presuma fatos ausentes.
Phishing exige tentativa de enganar o destinatário para realizar uma ação ou fornecer
informação; urgência isolada não basta. Responda exclusivamente com um objeto JSON:
{"classe":"phishing|legitimo","confianca":0.0,"acao_solicitada":"texto curto","indicios":["..."]}
"""


def build_prompt(
    text: str, technical: dict[str, float], examples: list[dict[str, Any]] | None = None
) -> list[dict]:
    messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]
    example: dict[str, Any]
    for example in examples or []:
        messages.append(
            {
                "role": "user",
                "content": f"E-MAIL:\n{example['text']}\n\nSINAIS:\n{json.dumps(example.get('technical', {}), ensure_ascii=False)}",
            }
        )
        messages.append(
            {
                "role": "assistant",
                "content": json.dumps(example["answer"], ensure_ascii=False),
            }
        )

    messages.append(
        {
            "role": "user",
            "content": f"E-MAIL:\n{text[:12_000]}\n\nSINAIS:\n{json.dumps(technical, ensure_ascii=False)}",
        }
    )
    return messages


def parse_json_response(response: str) -> dict[str, Any]:
    """Extrai o primeiro objeto JSON completo e valida os campos essenciais."""

    start: int = response.find("{")
    if start < 0:
        raise ValueError("A resposta não contém JSON.")

    depth: int = 0
    in_string: bool = False
    escaped: bool = False
    end: int | None = None
    char: str
    index: int
    for index, char in enumerate(response[start:], start=start):
        if escaped:
            escaped = False
            continue

        if char == "\\" and in_string:
            escaped = True
            continue

        if char == '"':
            in_string = not in_string
        elif not in_string:
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    end = index + 1
                    break

    if end is None:
        raise ValueError("JSON incompleto na resposta.")

    data: dict[str, Any] = json.loads(response[start:end])
    label: str = str(data.get("classe", "")).strip().lower()
    if label not in {"phishing", "legitimo", "legítimo"}:
        raise ValueError(f"Classe inválida: {label!r}")

    confidence: float = min(1.0, max(0.0, float(data.get("confianca", 0.5))))
    if label == "phishing":
        data["classe"] = "phishing"
    else:
        data["classe"] = "legitimo"

    data["confianca"] = confidence
    data.setdefault("acao_solicitada", "")
    data.setdefault("indicios", [])
    return data


def select_few_shot_examples(
    frame: pd.DataFrame, seed: int = 42
) -> list[dict[str, Any]]:
    """Seleciona três exemplos somente do treinamento: dois phishing e um legítimo."""

    train: Any = frame[frame["split"] == "train"]
    selected: pd.DataFrame = pd.concat(
        [
            train[train["label"] == 1].sample(
                n=min(2, sum(train["label"] == 1)), random_state=seed
            ),
            train[train["label"] == 0].sample(
                n=min(1, sum(train["label"] == 0)), random_state=seed
            ),
        ]
    )
    examples: list[dict[str, Any]] = []
    row: pd.Series
    _: Any
    for _, row in selected.iterrows():
        label: str = "legitimo"
        if int(row["label"]) == 1:
            label = "phishing"

        technical: dict[str, Any] = _technical_values(row)
        examples.append(
            {
                "text": row["text"],
                "technical": technical,
                "answer": {
                    "classe": label,
                    "confianca": 1.0,
                    "acao_solicitada": "exemplo rotulado do treinamento",
                    "indicios": [],
                },
            }
        )

    return examples


@dataclass
class TransformersLLM:
    model_name: str = DEFAULT_LLM_MODEL
    max_new_tokens: int = 180

    def __post_init__(self) -> None:
        error: BaseException
        try:
            import torch
            from transformers import (
                AutoModelForCausalLM,
                AutoTokenizer,
                BitsAndBytesConfig,
            )
        except ImportError as error:
            raise RuntimeError(
                'Instale as dependências com: pip install -e ".[llm]"'
            ) from error

        self.torch: Any = torch
        if not torch.cuda.is_available():
            raise RuntimeError(
                "O backend Transformers para Qwen requer GPU neste projeto. "
                "Em CPU, informe um arquivo GGUF quantizado com --gguf."
            )

        self.tokenizer: Any = AutoTokenizer.from_pretrained(self.model_name)
        kwargs: dict[str, Any] = {"device_map": "auto"}
        if torch.cuda.is_available():
            try:
                kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True)
            except Exception:
                kwargs["torch_dtype"] = torch.float16
        else:
            kwargs["torch_dtype"] = torch.float32

        self.model: Any = AutoModelForCausalLM.from_pretrained(
            self.model_name, **kwargs
        )

    def classify(self, messages: list[dict]) -> tuple[dict[str, Any], str]:
        encoded: Any = self.tokenizer.apply_chat_template(
            messages, add_generation_prompt=True, tokenize=True, return_tensors="pt"
        ).to(self.model.device)
        with self.torch.inference_mode():
            output: Any = self.model.generate(
                encoded,
                max_new_tokens=self.max_new_tokens,
                do_sample=False,
                pad_token_id=self.tokenizer.eos_token_id,
            )

        raw: str = self.tokenizer.decode(
            output[0][encoded.shape[-1] :], skip_special_tokens=True
        )
        return parse_json_response(raw), raw


@dataclass
class LlamaCppLLM:
    """Backend local para um GGUF quantizado compatível com llama.cpp."""

    gguf_path: str
    max_new_tokens: int = 180
    context_size: int = 16_384

    def __post_init__(self) -> None:
        error: BaseException
        try:
            from llama_cpp import Llama
        except ImportError as error:
            raise RuntimeError(
                'Instale o backend local com: pip install -e ".[llm-cpu]"'
            ) from error

        path: Path = Path(self.gguf_path)
        if not path.is_file():
            raise FileNotFoundError(f"Arquivo GGUF não encontrado: {path}")

        self.model: Any = Llama(
            model_path=str(path),
            n_ctx=self.context_size,
            n_gpu_layers=0,
            verbose=False,
        )

    def classify(self, messages: list[dict]) -> tuple[dict[str, Any], str]:
        response: Any = self.model.create_chat_completion(
            messages=messages,
            temperature=0.0,
            max_tokens=self.max_new_tokens,
        )
        raw: str = str(response["choices"][0]["message"]["content"])
        return parse_json_response(raw), raw


def evaluate_llm(
    data_path: str | Path,
    output_path: str | Path,
    model_name: str = DEFAULT_LLM_MODEL,
    gguf_path: str | None = None,
    split: str = "test",
    few_shot: bool = False,
    limit: int | None = None,
    seed: int = 42,
) -> pd.DataFrame:
    LOGGER.info("Iniciando avaliação exploratória de LLM no split %s.", split)
    frame: pd.DataFrame = pd.read_csv(data_path)
    examples: list[dict[str, Any]] = []
    if few_shot:
        examples = select_few_shot_examples(frame, seed=seed)

    evaluation: pd.DataFrame = frame[frame["split"] == split].copy()
    if limit:
        evaluation = evaluation.sample(n=min(limit, len(evaluation)), random_state=seed)

    classifier: LlamaCppLLM | TransformersLLM
    if gguf_path:
        classifier = LlamaCppLLM(gguf_path)
    else:
        classifier = TransformersLLM(model_name=model_name)

    rows: list[dict[str, Any]] = []
    row: pd.Series
    _: Any
    for _, row in evaluation.iterrows():
        technical: dict[str, Any] = _technical_values(row)
        exception: BaseException
        try:
            raw: str
            parsed: dict[str, Any]
            parsed, raw = classifier.classify(
                build_prompt(str(row["text"]), technical, examples)
            )
            prediction: int = int(parsed["classe"] == "phishing")
            confidence: float = float(parsed["confianca"])
            probability: float = 1.0 - confidence
            if prediction == 1:
                probability = confidence

            error: str = ""
        except Exception as exception:
            LOGGER.warning("Falha de classificação LLM (%s).", type(exception).__name__)
            parsed, raw, prediction, probability = {}, "", -1, float("nan")
            error = str(exception)

        rows.append(
            {
                "record_id": row["record_id"],
                "source": row.get("source", "unknown"),
                "label": int(row["label"]),
                "prediction": prediction,
                "probability_phishing": probability,
                "acao_solicitada": parsed.get("acao_solicitada", ""),
                "indicios": json.dumps(parsed.get("indicios", []), ensure_ascii=False),
                "raw_response": raw,
                "error": error,
            }
        )

    result: pd.DataFrame = pd.DataFrame(rows)
    output: Path = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    warn_before_overwrite(output, LOGGER)
    result.to_csv(output, index=False)
    LOGGER.info(
        "Avaliação LLM concluída: %s mensagens; saída em %s.", len(result), output
    )
    return result


def _technical_values(row: pd.Series) -> dict[str, Any]:
    """Isola a fronteira pandas: uma linha pode misturar strings e números."""
    technical: dict[str, Any] = {}
    key: str
    for key in row.index:
        if key.startswith("tech_"):
            technical[key] = row.get(key)

    return technical
