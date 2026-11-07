# scripts/prepare_legitimate_mailbox.py

Importa legítimos privados em duas etapas com revisão explícita antes da finalização.

[Código/arquivo original](../../scripts/prepare_legitimate_mailbox.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

scan lê MBOXs, remove histórico citado, anonimiza, verifica idioma/comprimento, hashes e duplicatas, reserva os candidatos mais recentes e grava planilha. A pessoa revisa incluir/revisado_privacidade. finalize exige exatamente target candidatos aprovados e sem hashes duplicados, então grava CSV final label=0.

## Entradas e saídas

scan: --input um ou mais MBOXs; --output padrão data/private/legitimos/legitimos_candidatos.csv; --reserve=400; --minimum-length=50. finalize: --input planilha, --output padrão data/private/legitimos/legitimos.csv; --target=300. CSVs em UTF-8 com BOM; resumo em stdout e logs com contagens.

## Dependências e integração

csv, hashlib, datetime, re; anonymize, email_parser.iter_mbox, prepare.language_score e logging_utils. O CSV final alimenta a fonte legitimos_privados em default.yaml.

Dependências internas detalhadas:

- [src/tcc_phishing/anonymize.py](../src/tcc_phishing/anonymize.py.md)
- [src/tcc_phishing/email_parser.py](../src/tcc_phishing/email_parser.py.md)
- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)
- [src/tcc_phishing/prepare.py](../src/tcc_phishing/prepare.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `argparse`, `csv`, `datetime`, `hashlib`, `logging`, `pathlib`, `re`, `tcc_phishing.anonymize`, `tcc_phishing.email_parser`, `tcc_phishing.logging_utils`, `tcc_phishing.prepare`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `strip_quoted_history(text: str) -> str` | Remove linhas citadas e interrompe em marcadores de histórico. |
| `date_score(value: str) -> float` | Converte data ISO em timestamp usado na ordenação. |
| `write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None` | Grava CSV de campos fixos em UTF-8 com BOM e cria diretório. |
| `scan(paths: list[Path], output: Path, reserve: int, minimum_length: int) -> None` | Gera candidatos anonimizados e status para revisão humana. |
| `finalize(input_path: Path, output: Path, target: int) -> None` | Valida seleção/revisão e grava CSV de legítimos aprovados. |
| `main() -> None` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código atual. A tipagem completa dos módulos antigos será feita nas etapas registradas no TODO.

## Parâmetros declarados

Na CLI com subcomandos, consulte `<comando> --help` para identificar a quais comandos cada opção pertence. Valores repetidos na tabela pertencem a parsers distintos.

| Opção/posicional | Definição atual |
|---|---|
| `--input` | `type=Path; nargs='+'; required=True` |
| `--output` | `type=Path; default=Path('data/private/legitimos/legitimos_candidatos.csv')` |
| `--reserve` | `type=int; default=400` |
| `--minimum-length` | `type=int; default=50` |
| `--input` | `type=Path; default=Path('data/private/legitimos/legitimos_candidatos.csv')` |
| `--output` | `type=Path; default=Path('data/private/legitimos/legitimos.csv')` |
| `--target` | `type=int; default=300` |

## Falhas, limites e reexecução

MBOX ausente causa erro; finalize recusa quantidade diferente ou hashes duplicados. scan/finalize sobrescrevem os destinos. Já há 300 legítimos finalizados: não repetir sobre a planilha revisada para testar o código. Marcação de privacidade não é auditoria automática.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python scripts/prepare_legitimate_mailbox.py --help
python scripts/prepare_legitimate_mailbox.py scan --input 'CAMINHO_DO_MBOX' --output .cache/exemplo/candidatos.csv
python scripts/prepare_legitimate_mailbox.py finalize --input .cache/exemplo/candidatos.csv --output .cache/exemplo/legitimos.csv --target 300
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
