"""Interface de linha de comando do projeto."""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


if TYPE_CHECKING:
    import numpy

import argparse
import json
import sys
import traceback
from logging import Logger
from pathlib import Path
from types import FrameType

import pandas as pd

from .anonymize import anonymize_text
from .bert_model import DEFAULT_BERT_MODEL, predict_bert_frame, train_bert
from .email_parser import ParsedEmail, parse_eml
from .evaluation import (
    bootstrap_intervals,
    external_source_summary,
    mcnemar_exact,
    metric_summary,
    evaluate_model,
    write_confusion_csv,
    prediction_vectors,
    write_prediction_csvs,
    write_metrics_json,
)
from .inference import prepare_prediction_row
from .llm_model import DEFAULT_LLM_MODEL, evaluate_llm
from .logging_utils import get_logger, setup_logging
from .models import load_artifact, predict_frame, train_sklearn_model
from .prepare import prepare_corpus

LOGGER: Logger = get_logger(__name__)


def _json(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, default=str))


def _prediction_row(parsed: ParsedEmail) -> tuple[pd.DataFrame, dict[str, float]]:
    return prepare_prediction_row(parsed)


def command_prepare(args: argparse.Namespace) -> None:
    frame: pd.DataFrame = prepare_corpus(args.config, args.output)
    _json(
        {
            "rows": len(frame),
            "classes": frame["label"].value_counts().to_dict(),
            "splits": frame["split"].value_counts().to_dict(),
            "sources": frame["source"].value_counts().to_dict(),
        }
    )


def command_train(args: argparse.Namespace) -> None:
    _json(train_sklearn_model(args.data, args.model, args.output, seed=args.seed))


def command_evaluate(args: argparse.Namespace) -> None:
    _json(
        evaluate_model(
            args.data,
            args.model,
            args.output,
            split=args.split,
            bootstrap_repetitions=args.bootstrap,
            seed=args.seed,
        )
    )


def command_compare(args: argparse.Namespace) -> None:
    _json(mcnemar_exact(args.first, args.second))


def command_predict(args: argparse.Namespace) -> None:
    if bool(args.text) == bool(args.eml):
        raise SystemExit("Informe exatamente um de --text ou --eml.")

    parsed: ParsedEmail
    if args.text:
        parsed = ParsedEmail(body_text=args.text)
    else:
        parsed = parse_eml(args.eml)

    _: Any
    frame: pd.DataFrame
    frame, _ = _prediction_row(parsed)
    artifact: dict[str, Any] = load_artifact(args.model)
    prediction: pd.Series = predict_frame(artifact, frame).iloc[0]
    label: str = "legitimo"
    if int(prediction["prediction"]) == 1:
        label = "phishing"

    _json(
        {
            "classe": label,
            "probabilidade_phishing": float(prediction["probability_phishing"]),
            "aviso": "Resultado experimental; não substitui análise humana.",
        }
    )


def command_train_bert(args: argparse.Namespace) -> None:
    _json(
        train_bert(
            args.data,
            args.output,
            model_name=args.base_model,
            seed=args.seed,
            epochs=args.epochs,
            batch_size=args.batch_size,
            gradient_accumulation_steps=args.gradient_accumulation,
            max_length=args.max_length,
        )
    )


def command_evaluate_bert(args: argparse.Namespace) -> None:
    import numpy as np

    frame: pd.DataFrame = pd.read_csv(args.data)
    evaluation: pd.DataFrame = frame[frame["split"] == args.split].copy()
    predictions: pd.DataFrame = predict_bert_frame(
        args.model, evaluation, batch_size=args.batch_size
    )
    probabilities: numpy.ndarray
    y_pred: numpy.ndarray
    y_true: numpy.ndarray
    y_true, y_pred, probabilities = prediction_vectors(predictions)
    report: dict = {
        "model": "bertimbau",
        "split": args.split,
        "rows": len(predictions),
    }
    if args.split == "external":
        report["external_by_source"] = external_source_summary(predictions)
        if len(np.unique(y_true)) > 1:
            report["combined_metrics_exploratory"] = metric_summary(
                y_true, y_pred, probabilities
            )

        report["note"] = (
            "Interprete cada fonte externa separadamente; a métrica combinada é apenas exploratória."
        )
    else:
        report["metrics"] = metric_summary(y_true, y_pred, probabilities)
        report["confidence_intervals_95"] = bootstrap_intervals(
            y_true, y_pred, probabilities, repetitions=args.bootstrap, seed=args.seed
        )

    output: Path = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    write_prediction_csvs(predictions, output)
    write_metrics_json(report, output)
    if args.split != "external":
        write_confusion_csv(report["metrics"], output / "confusion_matrix.csv")

    _json(report)


def command_evaluate_llm(args: argparse.Namespace) -> None:
    result: pd.DataFrame = evaluate_llm(
        args.data,
        args.output,
        model_name=args.base_model,
        gguf_path=args.gguf,
        split=args.split,
        few_shot=args.few_shot,
        limit=args.limit,
        seed=args.seed,
    )
    valid: pd.DataFrame = result[result["prediction"].isin([0, 1])].copy()
    if valid.empty:
        _json({"rows": len(result), "valid": 0, "errors": len(result)})
        return

    labels: numpy.ndarray = valid["label"].astype(int).to_numpy()
    predicted: numpy.ndarray = valid["prediction"].astype(int).to_numpy()
    probabilities: numpy.ndarray = (
        valid["probability_phishing"].astype(float).to_numpy()
    )
    output: dict = {
        "rows": len(result),
        "valid": len(valid),
        "errors": len(result) - len(valid),
    }
    if args.split == "external":
        output["external_by_source"] = external_source_summary(valid)
        if len(set(labels.tolist())) > 1:
            output["combined_metrics_exploratory"] = metric_summary(
                labels, predicted, probabilities
            )

        output["note"] = "Interprete cada fonte externa separadamente."
    else:
        output["metrics"] = metric_summary(labels, predicted, probabilities)

    metrics_path: Path = Path(args.output).with_suffix(
        Path(args.output).suffix + ".metrics.json"
    )
    metrics_path.write_text(
        json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    _json(output)


def command_review_sample(args: argparse.Namespace) -> None:
    frame: pd.DataFrame = pd.read_csv(args.data)
    candidates: Any = frame[
        (frame["label"] == 1) & (frame["split"].isin(["test", "external"]))
    ].copy()
    if candidates.empty:
        raise SystemExit("Não há mensagens de phishing em teste/externo.")

    size: int = min(args.size, len(candidates))
    sample: pd.DataFrame = candidates.sample(n=size, random_state=args.seed)
    pattern_columns: list[str] = []
    column: str
    for column in sample.columns:
        if column.startswith(("persuasao_", "acao_")):
            pattern_columns.append(column)

    output: Any = sample[
        ["record_id", "source", "subject", "body_text", *pattern_columns]
    ].copy()
    for column in pattern_columns:
        output[f"humano_{column}"] = ""

    output["observacoes"] = ""
    path: Path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(path, index=False)
    _json(
        {
            "output": str(path),
            "rows": len(output),
            "instruction": "Preencha as colunas humano_* com 0 ou 1.",
        }
    )


def build_parser() -> argparse.ArgumentParser:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        prog="tcc-phishing", description=__doc__
    )
    parser.add_argument(
        "--verbose", action="store_true", help="Exibe mensagens de diagnóstico."
    )
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser] = (
        parser.add_subparsers(dest="command", required=True)
    )

    _add_prepare_command(subparsers)
    _add_train_command(subparsers)
    _add_evaluate_command(subparsers)
    _add_compare_command(subparsers)
    _add_predict_command(subparsers)
    _add_bert_command(subparsers)
    _add_bert_eval_command(subparsers)
    _add_llm_command(subparsers)
    _add_review_command(subparsers)
    return parser


def _add_prepare_command(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Declara as opções do comando prepare sem mudar seus defaults."""
    prepare: argparse.ArgumentParser = subparsers.add_parser(
        "prepare", help="Prepara, anonimiza, deduplica e separa o corpus."
    )
    prepare.add_argument("--config", default="configs/default.yaml")
    prepare.add_argument("--output")
    prepare.set_defaults(func=command_prepare)


def _add_train_command(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Declara as opções do comando train sem mudar seus defaults."""
    train: argparse.ArgumentParser = subparsers.add_parser(
        "train",
        help="Treina NB, Regressão Logística ou SVM; opções técnicas são apenas exploratórias.",
    )
    train.add_argument("--data", required=True)
    train.add_argument(
        "--model", choices=["nb", "logreg", "svm", "technical", "hybrid"], required=True
    )
    train.add_argument("--output", required=True)
    train.add_argument("--seed", type=int, default=42)
    train.set_defaults(func=command_train)


def _add_evaluate_command(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Declara as opções do comando evaluate sem mudar seus defaults."""
    evaluate: argparse.ArgumentParser = subparsers.add_parser(
        "evaluate", help="Avalia um artefato joblib."
    )
    evaluate.add_argument("--data", required=True)
    evaluate.add_argument("--model", required=True)
    evaluate.add_argument("--output", required=True)
    evaluate.add_argument(
        "--split", default="test", choices=["test", "external", "validation"]
    )
    evaluate.add_argument("--bootstrap", type=int, default=1000)
    evaluate.add_argument("--seed", type=int, default=42)
    evaluate.set_defaults(func=command_evaluate)


def _add_compare_command(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Declara as opções do comando compare sem mudar seus defaults."""
    compare: argparse.ArgumentParser = subparsers.add_parser(
        "compare", help="Compara duas predições pelo teste de McNemar."
    )
    compare.add_argument("--first", required=True)
    compare.add_argument("--second", required=True)
    compare.set_defaults(func=command_compare)


def _add_predict_command(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Declara as opções do comando predict sem mudar seus defaults."""
    predict: argparse.ArgumentParser = subparsers.add_parser(
        "predict", help="Classifica texto ou arquivo .eml."
    )
    predict.add_argument("--model", required=True)
    predict.add_argument("--text")
    predict.add_argument("--eml")
    predict.set_defaults(func=command_predict)


def _add_bert_command(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Declara as opções do comando bert sem mudar seus defaults."""
    bert: argparse.ArgumentParser = subparsers.add_parser(
        "train-bert", help="Faz fine-tuning do BERTimbau (preferencialmente no Colab)."
    )
    bert.add_argument("--data", required=True)
    bert.add_argument("--output", required=True)
    bert.add_argument("--base-model", default=DEFAULT_BERT_MODEL)
    bert.add_argument("--epochs", type=int, default=3)
    bert.add_argument("--batch-size", type=int, default=8)
    bert.add_argument("--gradient-accumulation", type=int, default=2)
    bert.add_argument("--max-length", type=int, default=512)
    bert.add_argument("--seed", type=int, default=42)
    bert.set_defaults(func=command_train_bert)


def _add_bert_eval_command(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Declara as opções do comando bert_eval sem mudar seus defaults."""
    bert_eval: argparse.ArgumentParser = subparsers.add_parser(
        "evaluate-bert", help="Avalia um BERTimbau treinado."
    )
    bert_eval.add_argument("--data", required=True)
    bert_eval.add_argument("--model", required=True)
    bert_eval.add_argument("--output", required=True)
    bert_eval.add_argument(
        "--split", default="test", choices=["test", "external", "validation"]
    )
    bert_eval.add_argument("--batch-size", type=int, default=16)
    bert_eval.add_argument("--bootstrap", type=int, default=1000)
    bert_eval.add_argument("--seed", type=int, default=42)
    bert_eval.set_defaults(func=command_evaluate_bert)


def _add_llm_command(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Declara as opções do comando llm sem mudar seus defaults."""
    llm: argparse.ArgumentParser = subparsers.add_parser(
        "evaluate-llm",
        help="Comando exploratório de Qwen, fora do protocolo principal do TCC.",
    )
    llm.add_argument("--data", required=True)
    llm.add_argument("--output", required=True)
    llm.add_argument("--base-model", default=DEFAULT_LLM_MODEL)
    llm.add_argument(
        "--gguf", help="Arquivo Qwen GGUF quantizado para inferência local em CPU."
    )
    llm.add_argument(
        "--split", default="test", choices=["test", "external", "validation"]
    )
    llm.add_argument("--few-shot", action="store_true")
    llm.add_argument("--limit", type=int)
    llm.add_argument("--seed", type=int, default=42)
    llm.set_defaults(func=command_evaluate_llm)


def _add_review_command(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Declara as opções do comando review sem mudar seus defaults."""
    review: argparse.ArgumentParser = subparsers.add_parser(
        "review-sample", help="Gera planilha para validação humana dos padrões."
    )
    review.add_argument("--data", required=True)
    review.add_argument("--output", required=True)
    review.add_argument("--size", type=int, default=100)
    review.add_argument("--seed", type=int, default=42)
    review.set_defaults(func=command_review_sample)


def main(argv: list[str] | None = None) -> None:
    parser: argparse.ArgumentParser = build_parser()
    args: argparse.Namespace = parser.parse_args(argv)
    setup_logging(verbose=args.verbose)
    LOGGER.info("Iniciando comando %s.", args.command)

    error: BaseException
    try:
        args.func(args)
    except KeyboardInterrupt:
        LOGGER.warning("Comando %s interrompido pelo usuário.", args.command)
        raise SystemExit(130)
    except SystemExit as error:
        if error.code:
            LOGGER.error("Comando %s encerrado por validação.", args.command)

        raise
    except Exception as error:
        # A mensagem original permanece no console. O arquivo recebe apenas o
        # tipo da falha, pois exceções de terceiros podem conter dados privados.
        LOGGER.error("Falha no comando %s (%s).", args.command, type(error).__name__)
        if args.verbose:
            # Tracebacks formatados podem reproduzir linhas de código com texto
            # privado. Guardamos somente arquivo, linha e nome da função.
            locations: list[str] = []
            frame: FrameType
            line_number: int
            for frame, line_number in traceback.walk_tb(error.__traceback__):
                locations.append(
                    f"{Path(frame.f_code.co_filename).name}:{line_number} ({frame.f_code.co_name})"
                )

            LOGGER.debug("Local da falha: %s", " -> ".join(locations))

        print(str(error), file=sys.stderr)
        raise SystemExit(1) from error

    LOGGER.info("Comando %s concluído.", args.command)


if __name__ == "__main__":
    main()
