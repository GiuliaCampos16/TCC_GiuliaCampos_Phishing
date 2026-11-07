"""Avaliação zero/few-shot com uma LLM aberta, sem fine-tuning."""

from __future__ import annotations

import json
from dataclasses import dataclass
from logging import Logger
from pathlib import Path
from typing import Any

import pandas as pd

from .logging_utils import get_logger


LOGGER: Logger = get_logger(__name__)


DEFAULT_LLM_MODEL = "Qwen/Qwen3-4B-Instruct-2507"


SYSTEM_PROMPT = """Você é um classificador de segurança de e-mail.
Analise somente o conteúdo fornecido. Não acesse links e não presuma fatos ausentes.
Phishing exige tentativa de enganar o destinatário para realizar uma ação ou fornecer
informação; urgência isolada não basta. Responda exclusivamente com um objeto JSON:
{"classe":"phishing|legitimo","confianca":0.0,"acao_solicitada":"texto curto","indicios":["..."]}
"""


def build_prompt(text: str, technical: dict[str, float], examples: list[dict[str, Any]] | None = None) -> list[dict]:
    messages: list[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]
    for example in examples or []:
        messages.append(
            {
                "role": "user",
                "content": f"E-MAIL:\n{example['text']}\n\nSINAIS:\n{json.dumps(example.get('technical', {}), ensure_ascii=False)}",
            }
        )
        messages.append({"role": "assistant", "content": json.dumps(example["answer"], ensure_ascii=False)})
    messages.append(
        {
            "role": "user",
            "content": f"E-MAIL:\n{text[:12_000]}\n\nSINAIS:\n{json.dumps(technical, ensure_ascii=False)}",
        }
    )
    return messages


def parse_json_response(response: str) -> dict[str, Any]:
    """Extrai o primeiro objeto JSON completo e valida os campos essenciais."""

    start = response.find("{")
    if start < 0:
        raise ValueError("A resposta não contém JSON.")
    depth = 0
    in_string = False
    escaped = False
    end = None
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
    data = json.loads(response[start:end])
    label = str(data.get("classe", "")).strip().lower()
    if label not in {"phishing", "legitimo", "legítimo"}:
        raise ValueError(f"Classe inválida: {label!r}")
    confidence = min(1.0, max(0.0, float(data.get("confianca", 0.5))))
    data["classe"] = "phishing" if label == "phishing" else "legitimo"
    data["confianca"] = confidence
    data.setdefault("acao_solicitada", "")
    data.setdefault("indicios", [])
    return data


def select_few_shot_examples(frame: pd.DataFrame, seed: int = 42) -> list[dict[str, Any]]:
    """Seleciona três exemplos somente do treinamento: dois phishing e um legítimo."""

    train = frame[frame["split"] == "train"]
    selected = pd.concat(
        [
            train[train["label"] == 1].sample(n=min(2, sum(train["label"] == 1)), random_state=seed),
            train[train["label"] == 0].sample(n=min(1, sum(train["label"] == 0)), random_state=seed),
        ]
    )
    examples = []
    for _, row in selected.iterrows():
        examples.append(
            {
                "text": row["text"],
                "technical": {key: row.get(key) for key in row.index if key.startswith("tech_")},
                "answer": {
                    "classe": "phishing" if int(row["label"]) == 1 else "legitimo",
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
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        except ImportError as error:
            raise RuntimeError('Instale as dependências com: pip install -e ".[llm]"') from error
        self.torch = torch
        if not torch.cuda.is_available():
            raise RuntimeError(
                "O backend Transformers para Qwen requer GPU neste projeto. "
                "Em CPU, informe um arquivo GGUF quantizado com --gguf."
            )
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        kwargs: dict[str, Any] = {"device_map": "auto"}
        if torch.cuda.is_available():
            try:
                kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True)
            except Exception:
                kwargs["torch_dtype"] = torch.float16
        else:
            kwargs["torch_dtype"] = torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(self.model_name, **kwargs)

    def classify(self, messages: list[dict]) -> tuple[dict[str, Any], str]:
        encoded = self.tokenizer.apply_chat_template(
            messages, add_generation_prompt=True, tokenize=True, return_tensors="pt"
        ).to(self.model.device)
        with self.torch.inference_mode():
            output = self.model.generate(
                encoded,
                max_new_tokens=self.max_new_tokens,
                do_sample=False,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        raw = self.tokenizer.decode(output[0][encoded.shape[-1] :], skip_special_tokens=True)
        return parse_json_response(raw), raw


@dataclass
class LlamaCppLLM:
    """Backend local para um GGUF quantizado compatível com llama.cpp."""

    gguf_path: str
    max_new_tokens: int = 180
    context_size: int = 16_384

    def __post_init__(self) -> None:
        try:
            from llama_cpp import Llama
        except ImportError as error:
            raise RuntimeError('Instale o backend local com: pip install -e ".[llm-cpu]"') from error
        path = Path(self.gguf_path)
        if not path.is_file():
            raise FileNotFoundError(f"Arquivo GGUF não encontrado: {path}")
        self.model = Llama(
            model_path=str(path),
            n_ctx=self.context_size,
            n_gpu_layers=0,
            verbose=False,
        )

    def classify(self, messages: list[dict]) -> tuple[dict[str, Any], str]:
        response = self.model.create_chat_completion(
            messages=messages,
            temperature=0.0,
            max_tokens=self.max_new_tokens,
        )
        raw = str(response["choices"][0]["message"]["content"])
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
    frame = pd.read_csv(data_path)
    examples = select_few_shot_examples(frame, seed=seed) if few_shot else []
    evaluation = frame[frame["split"] == split].copy()
    if limit:
        evaluation = evaluation.sample(n=min(limit, len(evaluation)), random_state=seed)
    classifier = LlamaCppLLM(gguf_path) if gguf_path else TransformersLLM(model_name=model_name)
    rows = []
    for _, row in evaluation.iterrows():
        technical = {key: row.get(key) for key in row.index if key.startswith("tech_")}
        try:
            parsed, raw = classifier.classify(build_prompt(str(row["text"]), technical, examples))
            prediction = int(parsed["classe"] == "phishing")
            confidence = float(parsed["confianca"])
            probability = confidence if prediction == 1 else 1.0 - confidence
            error = ""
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
    result = pd.DataFrame(rows)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output, index=False)
    LOGGER.info("Avaliação LLM concluída: %s mensagens; saída em %s.", len(result), output)
    return result
