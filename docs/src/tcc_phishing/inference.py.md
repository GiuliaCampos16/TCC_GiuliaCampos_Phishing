# src/tcc_phishing/inference.py

Compartilha o preparo de mensagens para CLI e Streamlit.

[Código/arquivo original](../../../src/tcc_phishing/inference.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

prepare_prediction_row extrai sinais técnicos antes do mascaramento, anonimiza assunto/corpo e monta uma linha. include_metadata=True preserva record_id/subject/body_text/text da CLI; False preserva o formato anterior da interface, com text e sinais técnicos.

## Entradas e saídas

Entrada: ParsedEmail e include_metadata opcional. Saída: tuple[DataFrame, dict[str, float]]. Não lê nem grava arquivos.

## Dependências e integração

pandas, anonymize, email_parser e features. cli._prediction_row continua disponível e delega para este módulo; Streamlit chama a mesma função com metadados desativados.

Dependências internas detalhadas:

- [src/tcc_phishing/anonymize.py](anonymize.py.md)
- [src/tcc_phishing/email_parser.py](email_parser.py.md)
- [src/tcc_phishing/features.py](features.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `pandas`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `prepare_prediction_row(parsed: ParsedEmail, *, include_metadata: bool=True) -> tuple[pd.DataFrame, dict[str, float]]` | Prepara texto/sinais preservando as colunas esperadas por cada interface. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falhas propagam ao consumidor, que registra o tipo e preserva o tratamento da interface/CLI. Nenhuma configuração de logging no import e nenhum texto privado registrado.

## Uso

Módulo de biblioteca: importe as funções pelas dependências indicadas; não há execução direta necessária.

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
