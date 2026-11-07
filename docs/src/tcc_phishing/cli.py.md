# src/tcc_phishing/cli.py

Organiza todos os comandos públicos do pipeline e suas saídas JSON.

[Código/arquivo original](../../../src/tcc_phishing/cli.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

build_parser delega a auxiliares _add_*_command mantendo nomes, opções, valores padrão e handlers. main configura logs, despacha e trata falhas. _prediction_row delega para inference preservando seu contrato. Avaliação BERT reutiliza extração de vetores e escrita dos relatórios; as diferenças em relação à avaliação clássica permanecem nos chamadores. stdout continua reservado ao JSON.

## Entradas e saídas

Entradas: argumentos CLI e arquivos selecionados. Saídas: JSON em stdout, artefatos/relatórios e logs em stderr + logs/tcc_phishing.log. Os caminhos relativos são resolvidos a partir da pasta de execução.

## Dependências e integração

pandas; numpy no comando BERT; todos os módulos do pacote indicados nos links abaixo. Requer instalação editável. Extras bert/llm só são necessários para os respectivos comandos.

Dependências internas detalhadas:

- [src/tcc_phishing/anonymize.py](anonymize.py.md)
- [src/tcc_phishing/bert_model.py](bert_model.py.md)
- [src/tcc_phishing/email_parser.py](email_parser.py.md)
- [src/tcc_phishing/evaluation.py](evaluation.py.md)
- [src/tcc_phishing/inference.py](inference.py.md)
- [src/tcc_phishing/llm_model.py](llm_model.py.md)
- [src/tcc_phishing/logging_utils.py](logging_utils.py.md)
- [src/tcc_phishing/models.py](models.py.md)
- [src/tcc_phishing/prepare.py](prepare.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `argparse`, `json`, `logging`, `numpy`, `pandas`, `pathlib`, `sys`, `traceback`, `types`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `_json(value: Any) -> None` | Imprime resultado JSON em stdout sem misturar logs. |
| `_prediction_row(parsed: ParsedEmail) -> tuple[pd.DataFrame, dict[str, float]]` | Anonimiza mensagem e cria DataFrame de inferência com sinais. |
| `command_prepare(args: argparse.Namespace) -> None` | Executa preparação e imprime contagens em JSON. |
| `command_train(args: argparse.Namespace) -> None` | Executa treino clássico e imprime metadados em JSON. |
| `command_evaluate(args: argparse.Namespace) -> None` | Executa avaliação clássica e imprime relatório em JSON. |
| `command_compare(args: argparse.Namespace) -> None` | Executa comparação McNemar entre CSVs. |
| `command_predict(args: argparse.Namespace) -> None` | Valida texto/EML e devolve classe e probabilidade. |
| `command_train_bert(args: argparse.Namespace) -> None` | Encaminha parâmetros de fine-tuning ao adaptador BERT. |
| `command_evaluate_bert(args: argparse.Namespace) -> None` | Avalia checkpoint BERT e grava métricas/predições/erros. |
| `command_evaluate_llm(args: argparse.Namespace) -> None` | Avalia LLM e resume somente predições válidas. |
| `command_review_sample(args: argparse.Namespace) -> None` | Cria amostra e colunas humano_* para anotação. |
| `build_parser() -> argparse.ArgumentParser` | Declara comandos, opções, valores padrão e handlers CLI. |
| `_add_prepare_command(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None` | Declara as opções do comando prepare sem mudar seus defaults. |
| `_add_train_command(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None` | Declara as opções do comando train sem mudar seus defaults. |
| `_add_evaluate_command(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None` | Declara as opções do comando evaluate sem mudar seus defaults. |
| `_add_compare_command(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None` | Declara as opções do comando compare sem mudar seus defaults. |
| `_add_predict_command(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None` | Declara as opções do comando predict sem mudar seus defaults. |
| `_add_bert_command(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None` | Declara as opções do comando bert sem mudar seus defaults. |
| `_add_bert_eval_command(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None` | Declara as opções do comando bert_eval sem mudar seus defaults. |
| `_add_llm_command(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None` | Declara as opções do comando llm sem mudar seus defaults. |
| `_add_review_command(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None` | Declara as opções do comando review sem mudar seus defaults. |
| `main(argv: list[str] \| None=None) -> None` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Parâmetros declarados

Na CLI com subcomandos, consulte `<comando> --help` para identificar a quais comandos cada opção pertence. Valores repetidos na tabela pertencem a parsers distintos.

| Opção/posicional | Definição atual |
|---|---|
| `--verbose` | `action='store_true'; help='Exibe mensagens de diagnóstico.'` |
| `--config` | `default='configs/default.yaml'` |
| `--output` | `` |
| `--data` | `required=True` |
| `--model` | `choices=['nb', 'logreg', 'svm', 'technical', 'hybrid']; required=True` |
| `--output` | `required=True` |
| `--seed` | `type=int; default=42` |
| `--data` | `required=True` |
| `--model` | `required=True` |
| `--output` | `required=True` |
| `--split` | `default='test'; choices=['test', 'external', 'validation']` |
| `--bootstrap` | `type=int; default=1000` |
| `--seed` | `type=int; default=42` |
| `--first` | `required=True` |
| `--second` | `required=True` |
| `--model` | `required=True` |
| `--text` | `` |
| `--eml` | `` |
| `--data` | `required=True` |
| `--output` | `required=True` |
| `--base-model` | `default=DEFAULT_BERT_MODEL` |
| `--epochs` | `type=int; default=3` |
| `--batch-size` | `type=int; default=8` |
| `--gradient-accumulation` | `type=int; default=2` |
| `--max-length` | `type=int; default=512` |
| `--seed` | `type=int; default=42` |
| `--data` | `required=True` |
| `--model` | `required=True` |
| `--output` | `required=True` |
| `--split` | `default='test'; choices=['test', 'external', 'validation']` |
| `--batch-size` | `type=int; default=16` |
| `--bootstrap` | `type=int; default=1000` |
| `--seed` | `type=int; default=42` |
| `--data` | `required=True` |
| `--output` | `required=True` |
| `--base-model` | `default=DEFAULT_LLM_MODEL` |
| `--gguf` | `help='Arquivo Qwen GGUF quantizado para inferência local em CPU.'` |
| `--split` | `default='test'; choices=['test', 'external', 'validation']` |
| `--few-shot` | `action='store_true'` |
| `--limit` | `type=int` |
| `--seed` | `type=int; default=42` |
| `--data` | `required=True` |
| `--output` | `required=True` |
| `--size` | `type=int; default=100` |
| `--seed` | `type=int; default=42` |

## Falhas, limites e reexecução

--text e --eml são mutuamente exclusivos por validação. Erro operacional termina com 1 e mostra mensagem original no console; o arquivo guarda tipo/contexto. --verbose acrescenta DEBUG com frames da falha, sem mensagem privada da exceção. Interrupção gera 130; argparse preserva seu tratamento. review-sample gera até o tamanho pedido. JSON pode conter NaN em métricas de uma classe.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m tcc_phishing --help
python -m tcc_phishing --verbose predict --model artifacts/demo-nb.joblib --text "Confirme sua senha imediatamente"
```

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
