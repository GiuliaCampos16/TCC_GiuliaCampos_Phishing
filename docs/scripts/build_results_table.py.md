# scripts/build_results_table.py

Agrega metrics.json em tabela CSV e LaTeX para os resultados.

[Código/arquivo original](../../scripts/build_results_table.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

collect procura recursivamente metrics.json, seleciona relatórios com a chave metrics e coleta seis métricas, modelo, split e origem. main grava CSV e tabela LaTeX sem a coluna report.

## Entradas e saídas

--reports padrão reports/generated; --output=reports/generated/results_table.csv; --latex=reports/generated/results_table.tex. Reporta caminhos no stdout e quantidade de relatórios no logger.

## Dependências e integração

pandas, json/pathlib/argparse e logging_utils. A exportação pandas.to_latex usa Jinja2, que deve estar disponível no ambiente. Consome relatórios de evaluate/evaluate-bert; relatórios externos sem metrics são pulados.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `argparse`, `json`, `logging`, `pandas`, `pathlib`, `tcc_phishing.logging_utils`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `collect(root: Path) -> pd.DataFrame` | Agrega métricas dos relatórios JSON encontrados recursivamente. |
| `main() -> None` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Parâmetros declarados

Na CLI com subcomandos, consulte `<comando> --help` para identificar a quais comandos cada opção pertence. Valores repetidos na tabela pertencem a parsers distintos.

| Opção/posicional | Definição atual |
|---|---|
| `--reports` | `type=Path; default=Path('reports/generated')` |
| `--output` | `type=Path; default=Path('reports/generated/results_table.csv')` |
| `--latex` | `type=Path; default=Path('reports/generated/results_table.tex')` |

## Falhas, limites e reexecução

Sem relatórios válidos termina com SystemExit. JSON inválido/I/O/exportação propagam erro. Sobrescreve os destinos. O padrão amplo pode incluir demo: para ciência passar explicitamente reports/generated/real/test. O script não identifica automaticamente se uma métrica é científica.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python scripts/build_results_table.py --reports reports/generated/real/test --output reports/generated/real/results_table.csv --latex reports/generated/real/results_table.tex
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
