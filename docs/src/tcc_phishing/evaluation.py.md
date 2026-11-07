# src/tcc_phishing/evaluation.py

Calcula métricas, incerteza, análises de estresse e comparação pareada.

[Código/arquivo original](../../../src/tcc_phishing/evaluation.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

Métricas e bootstrap usam blocos explícitos, preservando chaves, chamadas aleatórias e ordem dos cálculos. prediction_vectors extrai arrays compartilhados; write_prediction_csvs e write_metrics_json isolam persistência reutilizada pela CLI BERT. evaluate_model mantém visões balanceada/13% e matriz somente nas condições anteriores. mcnemar_exact preserva a interseção pareada dos IDs. Saídas existentes geram aviso.

## Entradas e saídas

Entradas: corpus/modelo/split ou dois CSVs de predições. Saídas: metrics.json, predictions.csv, errors.csv e confusion_matrix.csv no teste. As predições/erros carregam campos do corpus e devem ser tratados como privados.

## Dependências e integração

numpy, pandas, scipy e scikit-learn; models e logging_utils. A CLI também reutiliza as funções de métricas em BERT/LLM; build_results_table agrega os JSONs.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](logging_utils.py.md)
- [src/tcc_phishing/models.py](models.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `json`, `logging`, `numpy`, `pandas`, `pathlib`, `scipy.stats`, `sklearn.metrics`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `metric_summary(y_true: np.ndarray, y_pred: np.ndarray, probabilities: np.ndarray) -> dict[str, float \| list]` | Calcula métricas binárias considerando phishing positivo. |
| `external_source_summary(predictions: pd.DataFrame) -> dict[str, dict]` | Resume cada fonte de acordo com as classes que ela contém. |
| `bootstrap_intervals(y_true: np.ndarray, y_pred: np.ndarray, probabilities: np.ndarray, repetitions: int=1000, seed: int=42) -> dict[str, dict[str, float]]` | Reamostra por classe para intervalos percentis de 95%. |
| `make_stress_subset(frame: pd.DataFrame, phishing_rate: float=0.13, seed: int=42) -> pd.DataFrame` | Cria subconjunto aproximando prevalência de phishing definida. |
| `make_balanced_subset(frame: pd.DataFrame, seed: int=42) -> pd.DataFrame` | Amostra a mesma quantidade de mensagens por classe. |
| `_metrics_for_frame(frame: pd.DataFrame) -> dict[str, float \| list]` | Extrai vetores de predições e delega às métricas. |
| `write_confusion_csv(metrics: dict, path: str \| Path) -> None` | Grava matriz de confusão com rótulos de linhas/colunas. |
| `evaluate_model(data_path: str \| Path, model_path: str \| Path, output_directory: str \| Path, split: str='test', bootstrap_repetitions: int=1000, seed: int=42) -> dict` | Orquestra inferência, métricas e exportação dos relatórios. |
| `mcnemar_exact(first_predictions: str \| Path, second_predictions: str \| Path) -> dict[str, float \| int]` | Compara discordâncias em predições unidas por record_id. |
| `prediction_vectors(predictions: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]` | Converte as colunas compartilhadas sem alterar dtype nem ordenação. |
| `write_prediction_csvs(predictions: pd.DataFrame, output: Path) -> None` | Grava as mesmas colunas, incluindo textos privados presentes no corpus. |
| `write_metrics_json(report: dict[str, Any], output: Path) -> None` | Mantém a serialização JSON anterior, inclusive NaN nas métricas indefinidas. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Split vazio gera erro. PR-AUC pode ser NaN com uma classe. Fontes só phishing medem recall; fontes só legítimas medem falsos positivos. McNemar exige IDs únicos e atualmente usa a interseção do merge; a auditoria deve garantir a mesma cobertura nos dois arquivos. Os 13% representam simulação. Saídas existentes são sobrescritas.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m tcc_phishing evaluate --data data/demo/corpus.csv --model artifacts/demo-nb.joblib --output reports/generated/demo-nb --bootstrap 100
```

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
