# src/tcc_phishing/email_parser.py

Converte mensagens MIME/EML/MBOX em ParsedEmail sem navegar ou executar conteúdo.

[Código/arquivo original](../../../src/tcc_phishing/email_parser.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

parse_eml ou parse_eml_bytes produzem Message e delegam a parse_message. O parser percorre partes MIME, coleta texto/HTML e somente as extensões dos anexos. Prefere corpo plain; usa HTML como fallback. Extrai cabeçalhos, data e nomes conhecidos; gera hash do identificador. iter_mbox fornece as mensagens uma a uma e fecha a caixa ao terminar.

## Entradas e saídas

Entradas: bytes EML, caminho EML/MBOX ou objeto Message. Saída: ParsedEmail com subject, body_text/body_html, cabeçalhos, data, hash, nomes e extensões. Dados ainda podem ser privados.

## Dependências e integração

Somente biblioteca padrão: email, mailbox, HTMLParser, dataclasses, hashlib e pathlib. Alimenta prepare.py, features.py, o importador, CLI e Streamlit.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `dataclasses`, `email`, `email.header`, `email.message`, `email.parser`, `email.utils`, `hashlib`, `html`, `html.parser`, `logging`, `mailbox`, `pathlib`, `re`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `ParsedEmail (classe)` | Estrutura dos campos extraídos de uma mensagem MIME. |
| `ParsedEmail.to_dict(self) -> dict[str, Any]` | Converte a dataclass em dicionário. |
| `HTMLTextExtractor (classe)` | Acumula texto de HTML ignorando script/style/noscript. |
| `HTMLTextExtractor.__init__(self) -> None` | Inicializa o estado usado pelo parser/classe. |
| `HTMLTextExtractor.handle_starttag(self, tag: str, attrs: list[tuple[str, str \| None]]) -> None` | Atualiza o estado quando uma tag HTML abre. |
| `HTMLTextExtractor.handle_endtag(self, tag: str) -> None` | Fecha o estado de tags e consolida elementos quando necessário. |
| `HTMLTextExtractor.handle_data(self, data: str) -> None` | Acumula fragmentos de texto conforme o estado do parser. |
| `HTMLTextExtractor.text(self) -> str` | Reúne fragmentos de texto visível. |
| `decode_mime_header(value: str \| None) -> str` | Decodifica cabeçalho MIME com fallback para valor original. |
| `html_to_text(html: str) -> str` | Converte HTML em texto sem executar seu conteúdo. |
| `_payload_text(part: Message) -> str` | Decodifica o corpo da parte MIME pelo charset declarado. |
| `_parse_date(value: str \| None) -> str` | Converte data do cabeçalho para ISO, ou devolve vazio. |
| `_known_names(message: Message) -> list[str]` | Extrai nomes e endereços dos cabeçalhos para mascaramento. |
| `parse_message(message: Message) -> ParsedEmail` | Percorre partes MIME e constrói ParsedEmail. |
| `parse_eml_bytes(content: bytes) -> ParsedEmail` | Converte bytes EML em mensagem estruturada. |
| `parse_eml(path: str \| Path) -> ParsedEmail` | Lê um arquivo EML e delega ao parser de bytes. |
| `iter_mbox(path: str \| Path) -> Iterator[ParsedEmail]` | Fornece mensagens do MBOX e garante fechamento da caixa. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Cabeçalhos/datas inválidos têm fallbacks locais; HTML malformado pode cair em remoção simples de tags. Erros de acesso a arquivos propagam ao chamador. O fallback HTML não oferece garantia de sanitização. Anexos não são abertos nem executados.

## Uso

Módulo de biblioteca: importe as funções pelas dependências indicadas; não há execução direta necessária.

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
