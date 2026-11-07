# src/tcc_phishing/bert_model.py

Adapta fine-tuning e inferência do BERTimbau ao corpus do projeto.

[Código/arquivo original](../../../src/tcc_phishing/bert_model.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

train_bert lê/separa os dados e coordena _tokenize_datasets, _training_arguments e _create_trainer antes de treinar e persistir. Os callbacks têm assinaturas explícitas. inspect.signature preserva compatibilidade com eval_strategy/evaluation_strategy e processing_class/tokenizer. predict_bert_frame mantém inferência em lotes CPU/GPU e limite de 512 tokens. Bibliotecas pesadas continuam carregadas apenas por _imports.

## Entradas e saídas

Entradas: CSV com text/label/split e checkpoint base neuralmind/bert-base-portuguese-cased; ou diretório treinado e DataFrame para inferência. Saída: diretório Hugging Face e tcc_model.json, ou DataFrame com probabilidade/classe. Treino usa max_length configurável; inferência atualmente fixa 512 tokens.

## Dependências e integração

numpy, pandas, scikit-learn, logging_utils e extra bert (torch, transformers, datasets, accelerate). A CLI oferece train-bert/evaluate-bert. GPU é recomendada; não é necessária para importar este módulo.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `datasets`, `inspect`, `json`, `logging`, `numpy`, `pandas`, `pathlib`, `sklearn.metrics`, `torch`, `transformers`, `types`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `_imports() -> dict[str, Any]` | Carrega dependências opcionais do BERT apenas quando necessário. |
| `train_bert(data_path: str \| Path, output_directory: str \| Path, model_name: str=DEFAULT_BERT_MODEL, seed: int=42, epochs: int=3, batch_size: int=8, gradient_accumulation_steps: int=2, max_length: int=512) -> dict` | Tokeniza train/validation, ajusta BERT e salva checkpoint/manifesto. |
| `predict_bert_frame(model_directory: str \| Path, frame: pd.DataFrame, batch_size: int=16) -> pd.DataFrame` | Executa inferência BERT em lotes e converte logits em classe. |
| `_tokenize_datasets(tokenizer: Any, train_dataset: Any, validation_dataset: Any, max_length: int) -> tuple[Any, Any]` | Fronteira dinâmica Hugging Face; conserva o truncamento usado no treino. |
| `_tokenize_datasets.tokenize(batch: dict[str, Any]) -> Any` | Adapta lote textual ao tokenizador e ao comprimento máximo. |
| `_training_arguments(modules: dict[str, Any], output: Path, seed: int, epochs: int, batch_size: int, gradient_accumulation_steps: int) -> Any` | Adapta nomes de parâmetros às versões suportadas do Transformers. |
| `_create_trainer(modules: dict[str, Any], model: Any, tokenizer: Any, train_dataset: Any, validation_dataset: Any, training_args: Any) -> Any` | Configura métricas/early stopping sem antecipar importações opcionais. |
| `_create_trainer.compute_metrics(prediction: Any) -> dict[str, float]` | Calcula medidas usadas pelo Trainer na validação. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Dependências ausentes geram orientação de instalação. Treino/validação vazios são recusados; falhas de checkpoint/download/GPU propagam. Dados privados exigem decisão de processamento antes do Colab. A integração de logging não captura automaticamente todas as barras/progressos do Trainer.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pip install -e ".[bert]"
python -m tcc_phishing train-bert --data data/processed/corpus.csv --output artifacts/bertimbau --epochs 3 --batch-size 8 --gradient-accumulation 2
```

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
