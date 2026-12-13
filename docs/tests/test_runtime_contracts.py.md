# tests/test_runtime_contracts.py

Testa integrações opcionais de modelos, rede, Streamlit e compilação.

[Código/arquivo original](../../tests/test_runtime_contracts.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Confere argumentos e persistência BERT, falhas LLM, coleta RNP simulada, formatos de inferência e composição acadêmica temporária. Na interface, verifica a busca por rodada, o carregamento somente após o clique, a mensagem para um modelo inválido e a orientação para pasta vazia ou ausente. Reutiliza a fixture que restaura o logger.

## Entradas e saídas

Entradas: mocks e dados sintéticos. Saídas: arquivos em tmp_path e asserts. O teste de composição usa Arial local e gera apenas PPTX/fontes temporárias; XeLaTeX é simulado.

## Dependências e integração

Usa pytest, pandas, NumPy, `unittest.mock` e módulos do projeto. A composição é pulada quando Pillow ou Arial estão indisponíveis. Os testes do seletor usam `streamlit.testing.v1.AppTest` quando o extra `app` está instalado.

Dependências internas detalhadas:

- [scripts/__init__.py](../scripts/__init__.py.md)
- [scripts/build_presentation.py](../scripts/build_presentation.py.md)
- [scripts/collect_rnp_catalog.py](../scripts/collect_rnp_catalog.py.md)
- [scripts/download_public_data.py](../scripts/download_public_data.py.md)
- [src/tcc_phishing/__init__.py](../src/tcc_phishing/__init__.py.md)
- [src/tcc_phishing/bert_model.py](../src/tcc_phishing/bert_model.py.md)
- [src/tcc_phishing/email_parser.py](../src/tcc_phishing/email_parser.py.md)
- [src/tcc_phishing/inference.py](../src/tcc_phishing/inference.py.md)
- [src/tcc_phishing/llm_model.py](../src/tcc_phishing/llm_model.py.md)
- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)
- [tests/test_logging.py](test_logging.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `csv`, `email.message`, `json`, `numpy`, `pandas`, `pathlib`, `pytest`, `scripts`, `subprocess`, `sys`, `tcc_phishing`, `tcc_phishing.email_parser`, `tcc_phishing.inference`, `tcc_phishing.logging_utils`, `types`, `typing`, `unittest.mock`, `urllib.error`, `zipfile`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `ModernArguments (classe)` | Simula a assinatura moderna, sem importar Transformers. |
| `ModernArguments.__init__(self, eval_strategy: str, **kwargs: Any) -> None` | Inicializa o estado usado pelo parser/classe. |
| `LegacyArguments (classe)` | Simula a assinatura antiga de avaliação. |
| `LegacyArguments.__init__(self, evaluation_strategy: str, **kwargs: Any) -> None` | Inicializa o estado usado pelo parser/classe. |
| `test_bert_training_arguments_preserve_version_compatibility(tmp_path: Path, modern: bool) -> None` | Confere assinaturas antiga/moderna dos argumentos BERT com os mesmos parâmetros. |
| `test_bert_tokenization_keeps_requested_training_limit() -> None` | Confere truncamento configurável e remoção da coluna textual na tokenização. |
| `test_bert_training_saves_checkpoint_and_manifest_without_gpu(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | Confere treino, métricas e persistência simulados sem GPU/checkpoint externo. |
| `test_llm_row_failure_is_preserved_without_private_logging(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | Preserva falhas por linha e impede conteúdo privado nos logs. |
| `test_collector_json_stdout_and_outputs_with_simulated_pages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None` | Confere coleta artificial, CSV e JSON stdout sem rede. |
| `test_monthly_404_is_recoverable_and_has_no_output(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | Confere ausência mensal recuperável sem criar arquivo parcial. |
| `test_interactive_preparation_preserves_consumer_columns() -> None` | Confere texto compartilhado e colunas específicas de CLI/Streamlit. |
| `test_streamlit_lists_runs_and_loads_only_the_selected_model` | Confere nomes repetidos em rodadas distintas, carregamento sob demanda e falha de artefato. |
| `test_streamlit_guides_user_when_there_are_no_models` | Confere o seletor e a orientação com pasta ausente ou vazia. |
| `test_academic_composition_and_compilation_are_isolated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None` | Confere PPTX/LaTeX temporários e duas passagens simuladas do compilador. |
| `test_academic_composition_and_compilation_are_isolated.make_temporary_directory(prefix: str) -> str` | Direciona as fontes LaTeX para a pasta temporária do teste. |
| `test_overwrite_warning_does_not_change_existing_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None` | Confere aviso de sobrescrita sem tocar no arquivo observado. |
| `test_script_runner_preserves_exit_code_and_caller_location(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, exit_code: int) -> None` | Preserva SystemExit e registra o arquivo chamador do script. |
| `test_script_runner_preserves_exit_code_and_caller_location.operation() -> None` | Simula encerramento de script com o código parametrizado. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Valida contratos e configuração; não comprova convergência/desempenho de BERT/LLM nem instalação funcional de XeLaTeX/pdftoppm.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_runtime_contracts.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
