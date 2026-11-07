# src/tcc_phishing/llm_model.py

Executa avaliação zero/few-shot opcional com Qwen, fora do protocolo principal.

[Código/arquivo original](../../../src/tcc_phishing/llm_model.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

build_prompt combina instrução, exemplos de treino e texto/sinais. parse_json_response encontra o primeiro objeto JSON balanceando chaves/strings e valida classe/confiança. select_few_shot_examples usa somente train. TransformersLLM carrega Qwen em GPU; LlamaCppLLM usa GGUF local em CPU. evaluate_llm processa mensagens, registra falhas por linha e exporta CSV.

## Entradas e saídas

Entradas: corpus, split, checkpoint ou GGUF, opção few-shot e limite. Saída: CSV com record_id, rótulo, predição/probabilidade, ação/indícios, raw_response e error; falhas recebem prediction=-1. O CLI escreve um JSON de métricas adicional. CSV é privado.

## Dependências e integração

pandas, logging_utils; opcionais torch/transformers/accelerate, bitsandbytes ou llama-cpp-python. Transformers exige GPU neste projeto; --gguf oferece caminho CPU. Sem imports pesados na carga do módulo.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `dataclasses`, `json`, `llama_cpp`, `logging`, `pandas`, `pathlib`, `torch`, `transformers`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `build_prompt(text: str, technical: dict[str, float], examples: list[dict[str, Any]] \| None=None) -> list[dict]` | Monta mensagens de sistema, exemplos opcionais e entrada da LLM. |
| `parse_json_response(response: str) -> dict[str, Any]` | Extrai JSON balanceado e normaliza classe/confiança. |
| `select_few_shot_examples(frame: pd.DataFrame, seed: int=42) -> list[dict[str, Any]]` | Seleciona até dois phishing e um legítimo somente de train. |
| `TransformersLLM (classe)` | Backend Qwen via Transformers/GPU. |
| `TransformersLLM.__post_init__(self) -> None` | Carrega backend, valida ambiente e prepara modelo/tokenizador. |
| `TransformersLLM.classify(self, messages: list[dict]) -> tuple[dict[str, Any], str]` | Gera resposta e retorna JSON interpretado junto do texto bruto. |
| `LlamaCppLLM (classe)` | Backend local CPU para GGUF via llama.cpp. |
| `LlamaCppLLM.__post_init__(self) -> None` | Carrega backend, valida ambiente e prepara modelo/tokenizador. |
| `LlamaCppLLM.classify(self, messages: list[dict]) -> tuple[dict[str, Any], str]` | Gera resposta e retorna JSON interpretado junto do texto bruto. |
| `evaluate_llm(data_path: str \| Path, output_path: str \| Path, model_name: str=DEFAULT_LLM_MODEL, gguf_path: str \| None=None, split: str='test', few_shot: bool=False, limit: int \| None=None, seed: int=42) -> pd.DataFrame` | Avalia mensagens e exporta predições e falhas individuais. |
| `_technical_values(row: pd.Series) -> dict[str, Any]` | Isola a fronteira pandas: uma linha pode misturar strings e números. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Resposta inválida, modelo ausente ou dependência faltante geram exceção; evaluate_llm preserva as falhas individuais no CSV e continua. raw_response/error podem conter dados privados e não são enviados ao logging. Confiança declarada pela LLM não equivale a probabilidade calibrada. Não é necessário executar este módulo para concluir o TCC atual.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m tcc_phishing evaluate-llm --help
```

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
