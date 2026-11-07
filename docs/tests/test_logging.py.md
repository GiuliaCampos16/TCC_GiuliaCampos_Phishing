# tests/test_logging.py

Verifica contrato do logging e separação entre stdout JSON e diagnóstico.

[Código/arquivo original](../../tests/test_logging.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Fixture isola/restaura handlers do projeto. Testa níveis/UTF-8/linha real, append/reconfiguração, handlers externos, fallback de arquivo e import sem efeitos. Subprocessos criam demo em tmp_path, executam prepare e simulam falha CLI com marcador privado para conferir que não chega ao arquivo de log.

## Entradas e saídas

Entradas: fixtures pytest, dados sintéticos temporários e um erro artificial. Saídas: arquivos apenas em tmp_path e asserts; nenhum dado científico é lido. stdin=DEVNULL torna subprocessos independentes do terminal herdado.

## Dependências e integração

pytest, PyYAML e pacote instalado; logging_utils e CLI. Subprocessos usam sys.executable, garantindo o mesmo interpretador da suíte.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `_pytest.capture`, `collections.abc`, `inspect`, `json`, `logging`, `os`, `pathlib`, `pytest`, `subprocess`, `sys`, `tcc_phishing.logging_utils`, `types`, `yaml`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `isolated_project_logger() -> Iterator[None]` | Isola/restaura handlers e fecha arquivos entre testes. |
| `test_logs_levels_utf8_and_actual_source_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None` | Confere níveis, acentos, dois destinos e linha real do chamador. |
| `test_reconfiguration_appends_without_duplicates_and_preserves_external_handlers(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None` | Confere append, troca de arquivo e preservação dos handlers externos sem duplicatas. |
| `test_file_failure_keeps_console_available(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None` | Confere que erro no destino mantenha console e arquivo preexistente intactos. |
| `test_import_does_not_configure_logging_or_create_files(tmp_path: Path) -> None` | Confere que importar/obter logger não crie handlers nem arquivos. |
| `test_cli_keeps_json_stdout_separate_from_logs(tmp_path: Path) -> None` | Confere JSON isolado de stderr/arquivo no prepare sintético em subprocesso. |
| `test_cli_failure_preserves_exit_code_without_recording_private_error(tmp_path: Path) -> None` | Confere código 1 e ausência de conteúdo privado no arquivo, inclusive no modo verbose. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falhas de stream, duplicação, formato, import ou privacidade produzem assertion/error. A fixture fecha arquivos e restaura configuração mesmo ao falhar. Não testa treino profundo, redes externas nem geração de apresentação.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_logging.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
