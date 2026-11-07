# src/tcc_phishing/bert_model.py

Adapta fine-tuning e inferência do BERTimbau ao corpus do projeto.

[Código/arquivo original](../../../src/tcc_phishing/bert_model.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

_imports carrega bibliotecas pesadas sob demanda. train_bert separa train/validation, tokeniza, monta Trainer com early stopping e melhor F1 de phishing, treina e salva modelo/tokenizador/manifesto. Seleciona parâmetros compatíveis por inspect.signature. predict_bert_frame carrega checkpoint, escolhe CPU/GPU, tokeniza em lotes e usa softmax/limiar 0.5.

## Entradas e saídas

Entradas: CSV com text/label/split e checkpoint base neuralmind/bert-base-portuguese-cased; ou diretório treinado e DataFrame para inferência. Saída: diretório Hugging Face e tcc_model.json, ou DataFrame com probabilidade/classe. Treino usa max_length configurável; inferência atualmente fixa 512 tokens.

## Dependências e integração

numpy, pandas, scikit-learn, logging_utils e extra bert (torch, transformers, datasets, accelerate). A CLI oferece train-bert/evaluate-bert. GPU é recomendada; não é necessária para importar este módulo.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `datasets`, `inspect`, `json`, `logging`, `numpy`, `pandas`, `pathlib`, `sklearn.metrics`, `torch`, `transformers`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `_imports()` | Carrega dependências opcionais do BERT apenas quando necessário. |
| `train_bert(data_path: str \| Path, output_directory: str \| Path, model_name: str=DEFAULT_BERT_MODEL, seed: int=42, epochs: int=3, batch_size: int=8, gradient_accumulation_steps: int=2, max_length: int=512) -> dict` | Tokeniza train/validation, ajusta BERT e salva checkpoint/manifesto. |
| `train_bert.tokenize(batch)` | Adapta lote textual ao tokenizador e ao comprimento máximo. |
| `train_bert.compute_metrics(prediction)` | Calcula medidas usadas pelo Trainer na validação. |
| `predict_bert_frame(model_directory: str \| Path, frame: pd.DataFrame, batch_size: int=16) -> pd.DataFrame` | Executa inferência BERT em lotes e converte logits em classe. |

As assinaturas refletem o código atual. A tipagem completa dos módulos antigos será feita nas etapas registradas no TODO.

## Falhas, limites e reexecução

Dependências ausentes geram orientação de instalação. Treino/validação vazios são recusados; falhas de checkpoint/download/GPU propagam. Dados privados exigem decisão de processamento antes do Colab. A integração de logging não captura automaticamente todas as barras/progressos do Trainer.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pip install -e ".[bert]"
python -m tcc_phishing train-bert --data data/processed/corpus.csv --output artifacts/bertimbau --epochs 3 --batch-size 8 --gradient-accumulation 2
```

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
