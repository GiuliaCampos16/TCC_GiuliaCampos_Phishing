# src/tcc_phishing/models.py

Treina, salva e utiliza classificadores clássicos e variantes exploratórias.

[Código/arquivo original](../../../src/tcc_phishing/models.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

build_model monta pipelines TF-IDF/NB, TF-IDF/regressão logística, palavras+caracteres/SVM calibrada ou atributos técnicos. train_sklearn_model lê train+validation, valida classes, ajusta modelo e grava artefato/metadata. O híbrido escolhe modelo textual na validação e cria probabilidades fora da amostra para treinar um meta-modelo. predict_frame aplica o artefato ao texto ou aos atributos e acrescenta probabilidade/classe.

## Entradas e saídas

Entrada de treino: CSV com text, label, split e, para technical/hybrid, atributos tech_*. Saídas: .joblib e .joblib.json. Inferência: dicionário de artefato + DataFrame -> cópia com probability_phishing/prediction. Limiar salvo: 0.5.

## Dependências e integração

joblib, numpy, pandas e scikit-learn; logging_utils. CLI/Streamlit/evaluation consomem os artefatos. NB, logreg e svm são o núcleo; technical/hybrid são exploratórios.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `joblib`, `json`, `logging`, `numpy`, `pandas`, `pathlib`, `sklearn.base`, `sklearn.calibration`, `sklearn.feature_extraction.text`, `sklearn.impute`, `sklearn.linear_model`, `sklearn.metrics`, `sklearn.model_selection`, `sklearn.naive_bayes`, `sklearn.pipeline`, `sklearn.preprocessing`, `sklearn.svm`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `_calibrated_svm(calibration_cv: int=3) -> Pipeline` | Monta TF-IDF de palavras/caracteres e SVM com calibração. |
| `build_model(name: str, calibration_cv: int=3) -> Pipeline` | Seleciona e constrói pipeline do classificador solicitado. |
| `_positive_probability(model: Any, inputs: Any) -> np.ndarray` | Obtém a probabilidade da classe phishing. |
| `_available_technical_columns(frame: pd.DataFrame) -> list[str]` | Seleciona atributos técnicos existentes no DataFrame. |
| `_training_frame(data_path: str \| Path) -> pd.DataFrame` | Valida colunas e seleciona train/validation para os clássicos. |
| `train_sklearn_model(data_path: str \| Path, model_name: str, output_path: str \| Path, seed: int=42) -> dict[str, Any]` | Treina pipeline e salva artefato e metadados. |
| `_select_text_model(frame: pd.DataFrame) -> tuple[str, dict[str, float]]` | Compara NB/SVM na validação para o híbrido. |
| `_train_hybrid(frame: pd.DataFrame, seed: int, calibration_cv: int, text_model_name: str, validation_scores: dict[str, float]) -> dict[str, Any]` | Treina modelos base e meta-modelo com probabilidades fora da amostra. |
| `load_artifact(path: str \| Path) -> dict[str, Any]` | Carrega joblib e verifica estrutura básica do artefato. |
| `predict_frame(artifact: dict[str, Any], frame: pd.DataFrame) -> pd.DataFrame` | Acrescenta probabilidade e classe a uma cópia do DataFrame. |

As assinaturas refletem o código atual. A tipagem completa dos módulos antigos será feita nas etapas registradas no TODO.

## Falhas, limites e reexecução

Valida colunas, conjunto de classes e quantidade mínima de exemplos; propaga falhas de treino/I/O. Carregue somente joblib de origem confiável. A seleção híbrida não usa o teste. O uso de train+validation nos clássicos difere do BERT e deve ser decidido no protocolo científico antes da avaliação definitiva.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m tcc_phishing train --data data/demo/corpus.csv --model nb --output artifacts/demo-nb.joblib
```

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
