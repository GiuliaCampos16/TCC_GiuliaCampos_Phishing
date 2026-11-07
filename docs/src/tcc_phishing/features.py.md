# src/tcc_phishing/features.py

Extrai sinais técnicos offline de HTML, URLs, cabeçalhos e anexos.

[Código/arquivo original](../../../src/tcc_phishing/features.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

HTMLSignalParser conta elementos e associa texto de âncoras a href. Helpers normalizam URLs, aproximam domínio base, detectam IP, calculam entropia e interpretam resultados SPF/DKIM/DMARC. extract_technical_features combina sinais numéricos; explain_technical_features gera frases factuais dos sinais presentes.

## Entradas e saídas

Entrada: ParsedEmail antes da anonimização. Saída: dict[str, float] com tech_*; explicador devolve list[str]. Ausência de autenticação é -1; pass=1, demais estados reconhecidos=0. Não faz I/O de rede.

## Dependências e integração

Biblioteca padrão e email_parser. Preparação, CLI e Streamlit usam esses sinais; modelos technical/hybrid e prompts LLM podem consumi-los. Não integra a comparação textual principal do TCC.

Dependências internas detalhadas:

- [src/tcc_phishing/email_parser.py](email_parser.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `collections`, `email.utils`, `html.parser`, `ipaddress`, `math`, `re`, `urllib.parse`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `HTMLSignalParser (classe)` | Conta elementos HTML e relaciona href ao texto de âncora. |
| `HTMLSignalParser.__init__(self) -> None` | Inicializa o estado usado pelo parser/classe. |
| `HTMLSignalParser.handle_starttag(self, tag: str, attrs: list[tuple[str, str \| None]]) -> None` | Atualiza o estado quando uma tag HTML abre. |
| `HTMLSignalParser.handle_data(self, data: str) -> None` | Acumula fragmentos de texto conforme o estado do parser. |
| `HTMLSignalParser.handle_endtag(self, tag: str) -> None` | Fecha o estado de tags e consolida elementos quando necessário. |
| `_safe_html_signals(html: str) -> HTMLSignalParser` | Obtém contagens mesmo quando HTML produz falha parcial. |
| `_normalized_url(url: str) -> str` | Uniformiza protocolo ofuscado e pontuação final de URL. |
| `_host(url: str) -> str` | Extrai hostname com tolerância a URL inválida. |
| `_address_domain(header: str) -> str` | Extrai domínio de endereço presente no cabeçalho. |
| `_base_domain(host: str) -> str` | Aproxima domínio registrável sem consultar rede. |
| `_is_ip(host: str) -> bool` | Verifica se hostname é um endereço IP válido. |
| `_entropy(value: str) -> float` | Calcula entropia de Shannon dos caracteres. |
| `_auth_status(auth_results: str, protocol: str) -> int` | Codifica resultado textual de SPF/DKIM/DMARC. |
| `_anchor_mismatch(href: str, text: str) -> bool` | Compara domínio visível da âncora com seu destino. |
| `extract_technical_features(parsed: ParsedEmail) -> dict[str, float]` | Combina sinais de URL, HTML, remetentes, anexos e autenticação. |
| `explain_technical_features(features: dict[str, float]) -> list[str]` | Traduz sinais presentes em frases factuais. |

As assinaturas refletem o código atual. A tipagem completa dos módulos antigos será feita nas etapas registradas no TODO.

## Falhas, limites e reexecução

Domínio base é uma aproximação, não uma lista pública completa de sufixos. Campos ausentes não comprovam ausência de ameaça. HTML problemático preserva contagens parciais. RNP textual não oferece os cabeçalhos/HTML completos necessários para comparação técnica justa.

## Uso

Módulo de biblioteca: importe as funções pelas dependências indicadas; não há execução direta necessária.

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
