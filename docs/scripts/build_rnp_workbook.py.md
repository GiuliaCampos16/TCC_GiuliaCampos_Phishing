# scripts/build_rnp_workbook.py

Transforma CSVs e metadados da RNP em planilha XLSX de auditoria.

[Código/arquivo original](../../scripts/build_rnp_workbook.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

read_csv lê com BOM; safe_cell neutraliza prefixos de fórmula nos campos textuais das abas de dados. build monta resumo, mensagens, auditoria e dicionário; calcula período, formata tabelas/colunas, cria hyperlinks e salva XLSX.

## Entradas e saídas

--dataset=data/raw/rnp/rnp.csv; --audit=data/raw/rnp/rnp_catalogo_auditoria.csv; --metadata=data/raw/rnp/rnp_catalogo_metadata.json; --output=data/raw/rnp/rnp_catalogo_300.xlsx. Saída: XLSX com quatro abas, caminho no stdout e contagem no log.

## Dependências e integração

Extra data (openpyxl), csv/json/datetime e logging_utils. Depende das três saídas do coletor; a planilha apoia auditoria, enquanto o treinamento lê o CSV.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `argparse`, `csv`, `datetime`, `json`, `logging`, `openpyxl`, `openpyxl.cell.cell`, `openpyxl.styles`, `openpyxl.styles.fills`, `openpyxl.styles.fonts`, `openpyxl.workbook.workbook`, `openpyxl.worksheet.table`, `openpyxl.worksheet.worksheet`, `pathlib`, `tcc_phishing.logging_utils`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]` | Lê cabeçalho e linhas CSV usando UTF-8 com BOM. |
| `safe_cell(value: str) -> str` | Prefixa texto que poderia virar fórmula de planilha. |
| `style_header(sheet: Worksheet) -> None` | Aplica preenchimento, fonte e alinhamento no cabeçalho XLSX. |
| `add_data_sheet(workbook: Workbook, name: str, path: Path) -> None` | Monta aba tabular com estilos, filtros e hyperlinks da fonte. |
| `build(dataset: Path, audit: Path, metadata: Path, output: Path) -> None` | Monta as quatro abas da planilha e salva XLSX. |
| `main() -> None` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Parâmetros declarados

Na CLI com subcomandos, consulte `<comando> --help` para identificar a quais comandos cada opção pertence. Valores repetidos na tabela pertencem a parsers distintos.

| Opção/posicional | Definição atual |
|---|---|
| `--dataset` | `type=Path; default=Path('data/raw/rnp/rnp.csv')` |
| `--audit` | `type=Path; default=Path('data/raw/rnp/rnp_catalogo_auditoria.csv')` |
| `--metadata` | `type=Path; default=Path('data/raw/rnp/rnp_catalogo_metadata.json')` |
| `--output` | `type=Path; default=Path('data/raw/rnp/rnp_catalogo_300.xlsx')` |

## Falhas, limites e reexecução

Arquivos/campos ausentes ou datas inválidas propagam erro. Sobrescreve o XLSX. Limitação atual: o texto do resumo chama RNP de conjunto externo, enquanto default.yaml usa main; corrigir na revisão futura. Hyperlinks ficam no XLSX, mas não são abertos ao gerar.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pip install -e ".[data]"
python scripts/build_rnp_workbook.py --output .cache/rnp-auditoria.xlsx
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
