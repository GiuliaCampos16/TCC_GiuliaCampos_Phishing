# src/tcc_phishing/prepare.py

Constrói o corpus anonimizado e divide campanhas inteiras entre os conjuntos.

[Código/arquivo original](../../../src/tcc_phishing/prepare.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

prepare_corpus coordena _read_source_records, _filter_source_records e _select_main_records, depois assign_campaigns/grouped_split e gravação. Filtros, ordem de fontes, hashes e chamadas aleatórias permanecem iguais. Helpers nomeados substituem lambdas e loops explícitos substituem comprehensions. Logs mostram leitura por fonte, retenção após filtros, campanhas e total final; a escrita avisa antes de sobrescrever.

## Entradas e saídas

Entradas: YAML e fontes EML/MBOX/CSV/texto. Saída: corpus CSV e DataFrame com record_id, source/source_role, label, subject, body_text, text, dados de idioma, exact_hash, campaign_id, split e atributos/padrões. Consulte iter_source para formatos e colunas dos YAMLs para mapeamento.

## Dependências e integração

pandas, PyYAML, langdetect e scikit-learn. Dependências internas: parser, anonimização, features, patterns e logging_utils. Executado pela CLI prepare; o importador também usa language_score.

Dependências internas detalhadas:

- [src/tcc_phishing/anonymize.py](anonymize.py.md)
- [src/tcc_phishing/email_parser.py](email_parser.py.md)
- [src/tcc_phishing/features.py](features.py.md)
- [src/tcc_phishing/logging_utils.py](logging_utils.py.md)
- [src/tcc_phishing/patterns.py](patterns.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `csv`, `hashlib`, `langdetect`, `logging`, `pandas`, `pathlib`, `random`, `sklearn.feature_extraction.text`, `sklearn.neighbors`, `typing`, `yaml`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `load_config(path: str \| Path) -> dict[str, Any]` | Carrega parâmetros YAML da preparação. |
| `language_score(text: str, expected: str='pt') -> tuple[str, float]` | Identifica idioma e confiança com fallback em falhas. |
| `_record_from_parsed(parsed: ParsedEmail, source: dict[str, Any], source_file: str) -> dict[str, Any]` | Extrai sinais, anonimiza texto e associa metadados da fonte. |
| `_iter_eml_directory(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]` | Lê EMLs da fonte e registra falhas individuais. |
| `_iter_mbox_file(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]` | Converte mensagens MBOX em registros de corpus. |
| `_iter_text_file(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]` | Converte um arquivo textual em registro da fonte. |
| `_iter_csv(path: Path, source: dict[str, Any]) -> Iterator[dict[str, Any]]` | Mapeia colunas configuradas do CSV para registros padronizados. |
| `iter_source(source: dict[str, Any]) -> Iterator[dict[str, Any]]` | Seleciona leitor por formato e disponibilidade da fonte. |
| `_UnionFind (classe)` | Mantém componentes conectados das mensagens semelhantes. |
| `_UnionFind.__init__(self, size: int) -> None` | Inicializa o estado usado pelo parser/classe. |
| `_UnionFind.find(self, item: int) -> int` | Localiza representante do componente, comprimindo caminhos. |
| `_UnionFind.union(self, left: int, right: int) -> None` | Une componentes de mensagens da mesma classe. |
| `assign_campaigns(frame: pd.DataFrame, threshold: float=0.9) -> pd.Series` | Usa TF-IDF de caracteres, vizinhança cosseno e componentes para formar campanhas. |
| `grouped_split(frame: pd.DataFrame, ratios: dict[str, float], seed: int) -> pd.Series` | Distribui campanhas inteiras aproximando a proporção por classe. |
| `_campaign_size(group: tuple[Any, list[Any]]) -> int` | Critério de ordenação nomeado para deixar o split fácil de acompanhar. |
| `_read_source_records(config: dict[str, Any]) -> list[dict[str, Any]]` | Mantém a ordem das fontes e contabiliza sua contribuição bruta. |
| `_filter_source_records(records: list[dict[str, Any]], config: dict[str, Any]) -> pd.DataFrame` | Filtra comprimento e idioma antes da deduplicação exata por classe. |
| `_filter_source_records.detect_language(text: str) -> tuple[str, float]` | Identifica idioma/confiança usando os parâmetros da configuração. |
| `_filter_source_records.detected_name(result: tuple[str, float]) -> str` | Seleciona o nome do idioma no resultado da detecção. |
| `_filter_source_records.detected_confidence(result: tuple[str, float]) -> float` | Seleciona a confiança no resultado da detecção. |
| `_text_hash(value: str) -> str` | Hash do texto já normalizado; não acrescenta informação ao corpus. |
| `_select_main_records(main: pd.DataFrame, maximum: int, seed: int) -> pd.DataFrame` | Limita cada classe com a mesma amostragem e semente usadas anteriormente. |
| `prepare_corpus(config_path: str \| Path, output: str \| Path \| None=None) -> pd.DataFrame` | Orquestra leitura, filtros, campanhas, splits e gravação. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Fonte ausente gera WARNING e é ignorada; falhas de leitura por arquivo são registradas e podem ser puladas. Fontes principais sem as duas classes, proporções inválidas ou ausência de registros causam erro. minimum_per_class apenas avisa. IDs main/external podem coincidir: audite separadamente. Não há agrupamento de similaridade entre essas bases. Reexecutar sobrescreve o CSV e pode mudar o corpus se as fontes mudarem.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m tcc_phishing prepare --config configs/demo.yaml
```

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
