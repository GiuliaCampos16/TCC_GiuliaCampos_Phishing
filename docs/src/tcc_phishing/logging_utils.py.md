# src/tcc_phishing/logging_utils.py

Centraliza logs legíveis no console e em arquivo com origem de cada registro.

[Código/arquivo original](../../../src/tcc_phishing/logging_utils.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

get_logger mantém registros no namespace tcc_phishing. setup_logging configura somente handlers próprios, sem duplicação ou efeitos no import. run_logged_script centraliza início/fim, interrupções e erros dos scripts, preservando exceções/códigos de saída; stacklevel aponta ao entrypoint. warn_before_overwrite registra WARNING e não bloqueia nem modifica o destino.

## Entradas e saídas

setup_logging(log_file: str | Path = 'logs/tcc_phishing.log', *, verbose: bool = False) -> None; get_logger(name: str) -> logging.Logger. Formato: INFO | módulo | arquivo.py:linha | mensagem. INFO é padrão; verbose habilita DEBUG. WARNING/ERROR também aparecem nos dois destinos.

## Dependências e integração

Apenas logging, sys e pathlib. Entrypoints configuram; bibliotecas só chamam get_logger. Nenhum arquivo/handler é criado durante o import. Handlers de terceiros permanecem instalados; sua política própria de formatação não é alterada.

Imports encontrados (incluindo opcionais/locais): `__future__`, `collections.abc`, `logging`, `pathlib`, `sys`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `_ProjectHandler (classe)` | Marca handlers pertencentes à biblioteca de logging. |
| `_ConsoleHandler (classe)` | Distingue handler próprio de stderr dos handlers externos. |
| `_FileHandler (classe)` | Distingue handler próprio de arquivo dos handlers externos. |
| `get_logger(name: str) -> logging.Logger` | Retorna logger no namespace do projeto, sem configurar handlers. |
| `setup_logging(log_file: str \| Path='logs/tcc_phishing.log', *, verbose: bool=False) -> None` | Configura handlers próprios em stderr e arquivo append UTF-8. |
| `warn_before_overwrite(path: str \| Path, logger: logging.Logger) -> None` | Avisa antes de substituir saída existente, sem bloquear a operação. |
| `run_logged_script(operation: Callable[[], None], logger: logging.Logger) -> None` | Centraliza execução e logs dos scripts, preservando falhas e interrupções. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha de abertura/criação do arquivo emite WARNING e mantém console ativo. O arquivo não tem rotação nem identificadores/threads/timestamps. Reconfigurar fecha nossos handles anteriores, inclusive no Streamlit. Não é um agregador de logs nativos do LaTeX/Hugging Face. Não registre corpos de mensagens, prompts ou exceções brutas com dados pessoais.

## Uso

Módulo de biblioteca: importe as funções pelas dependências indicadas; não há execução direta necessária.

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
