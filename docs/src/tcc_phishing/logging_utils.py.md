# src/tcc_phishing/logging_utils.py

Centraliza logs legíveis no console e em arquivo com origem de cada registro.

[Código/arquivo original](../../../src/tcc_phishing/logging_utils.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

get_logger retorna um logger abaixo de tcc_phishing, prefixando nomes de scripts quando necessário. setup_logging remove/fecha somente os handlers próprios, configura nível e console stderr, cria a pasta e abre arquivo em append UTF-8. Classes privadas marcam os handlers para distinguir aqueles instalados por terceiros. A propagação para o root é desativada para evitar duplicação.

## Entradas e saídas

setup_logging(log_file: str | Path = 'logs/tcc_phishing.log', *, verbose: bool = False) -> None; get_logger(name: str) -> logging.Logger. Formato: INFO | módulo | arquivo.py:linha | mensagem. INFO é padrão; verbose habilita DEBUG. WARNING/ERROR também aparecem nos dois destinos.

## Dependências e integração

Apenas logging, sys e pathlib. Entrypoints configuram; bibliotecas só chamam get_logger. Nenhum arquivo/handler é criado durante o import. Handlers de terceiros permanecem instalados; sua política própria de formatação não é alterada.

Imports encontrados (incluindo opcionais/locais): `__future__`, `logging`, `pathlib`, `sys`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `_ProjectHandler (classe)` | Marca handlers pertencentes à biblioteca de logging. |
| `_ConsoleHandler (classe)` | Distingue handler próprio de stderr dos handlers externos. |
| `_FileHandler (classe)` | Distingue handler próprio de arquivo dos handlers externos. |
| `get_logger(name: str) -> logging.Logger` | Retorna logger no namespace do projeto, sem configurar handlers. |
| `setup_logging(log_file: str \| Path='logs/tcc_phishing.log', *, verbose: bool=False) -> None` | Configura handlers próprios em stderr e arquivo append UTF-8. |

As assinaturas refletem o código atual. A tipagem completa dos módulos antigos será feita nas etapas registradas no TODO.

## Falhas, limites e reexecução

Falha de abertura/criação do arquivo emite WARNING e mantém console ativo. O arquivo não tem rotação nem identificadores/threads/timestamps. Reconfigurar fecha nossos handles anteriores, inclusive no Streamlit. Não é um agregador de logs nativos do LaTeX/Hugging Face. Não registre corpos de mensagens, prompts ou exceções brutas com dados pessoais.

## Uso

Módulo de biblioteca: importe as funções pelas dependências indicadas; não há execução direta necessária.

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
