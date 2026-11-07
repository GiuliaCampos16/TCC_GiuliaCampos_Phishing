# scripts/collect_rnp_catalog.py

Coleta transcrições públicas da RNP com deduplicação e trilha de auditoria.

[Código/arquivo original](../../scripts/collect_rnp_catalog.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

fetch valida domínio/tentativas; parse_detail extrai campos e delega rótulos a _detail_tags. collect controla listagens, seleção, deduplicação e falhas recuperáveis. _write_collection_results grava seleção, auditoria e metadados, avisando antes de sobrescrever. Progresso fica no logging; main preserva o JSON final em stdout.

## Entradas e saídas

Parâmetros: --target=300, --output=data/raw/rnp, --delay=0.35, --max-pages=100. Saídas: rnp.csv, rnp_catalogo_auditoria.csv e rnp_catalogo_metadata.json. Campos de anotação ficam vazios para revisão humana.

## Dependências e integração

Biblioteca padrão (urllib, csv, html, hashlib, json, re, time) e logging_utils. Usa rede apenas para o Catálogo da RNP; não baixa imagens nem acessa links dentro das mensagens. build_rnp_workbook consome as três saídas; prepare usa rnp.csv.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `argparse`, `csv`, `datetime`, `hashlib`, `html`, `json`, `logging`, `pathlib`, `re`, `tcc_phishing.logging_utils`, `time`, `typing`, `urllib.error`, `urllib.parse`, `urllib.request`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `fetch(url: str, retries: int=4) -> str` | Busca página da RNP com domínio permitido, timeout e tentativas limitadas. |
| `plain(fragment: str) -> str` | Remove tags de fragmento e uniformiza espaços/entidades HTML. |
| `first_group(pattern: str, page: str) -> str` | Extrai e limpa a primeira correspondência de um padrão HTML. |
| `remove_rnp_notice(content: str) -> str` | Remove aviso padronizado anterior à transcrição. |
| `normalize_for_hash(text: str) -> str` | Uniformiza caixa e espaços antes do hash de duplicatas da coleta. |
| `safe_for_spreadsheet(value: object) -> object` | Neutraliza prefixos de fórmula em valores gravados no CSV. |
| `parse_detail(fraud_id: str, page: str, order: int, collected_at: str) -> dict[str, object]` | Extrai campos públicos da página da fraude e calcula hash do texto. |
| `_detail_tags(page: str) -> list[str]` | Localiza o bloco HTML antes de extrair e limpar cada rótulo público. |
| `write_csv(path: Path, rows: list[dict[str, object]]) -> None` | Grava CSV de campos fixos em UTF-8 com BOM e cria diretório. |
| `collect(target: int, output_dir: Path, delay: float, max_pages: int) -> dict[str, object]` | Percorre listagens da RNP e grava mensagens, auditoria e metadados da coleta. |
| `_write_collection_results(selected: list[dict[str, object]], audit: list[dict[str, object]], output_dir: Path, collected_at: str, target: int) -> dict[str, object]` | Persiste seleção e auditoria sem misturar a escrita com a navegação. |
| `main() -> None` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Parâmetros declarados

Na CLI com subcomandos, consulte `<comando> --help` para identificar a quais comandos cada opção pertence. Valores repetidos na tabela pertencem a parsers distintos.

| Opção/posicional | Definição atual |
|---|---|
| `--target` | `type=int; default=300` |
| `--output` | `type=Path; default=Path('data/raw/rnp')` |
| `--delay` | `type=float; default=0.35` |
| `--max-pages` | `type=int; default=100` |

## Falhas, limites e reexecução

Valida target/delay/max-pages e domínio. Falhas em detalhes entram na auditoria; falha da listagem pode interromper execução. Pode terminar abaixo da meta se páginas acabarem; confira metadados. Sobrescreve saídas. A coleta atual já existe; comando abaixo é referência para uma nova coleta deliberada.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python scripts/collect_rnp_catalog.py --help
python scripts/collect_rnp_catalog.py --target 300 --output .cache/nova-coleta-rnp
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
