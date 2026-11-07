# scripts/download_public_data.py

Baixa arquivos públicos de Phishing Pot e listas em português para auditoria.

[Código/arquivo original](../../scripts/download_public_data.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

main escolhe dataset. fetch_phishing_pot baixa ZIP em memória e extrai apenas EMLs por caminhos validados. fetch_ubuntu/fetch_debian percorrem anos e meses, descompactam gzip e salvam MBOX. _fetch_monthly ignora HTTP 404 e propaga outros erros.

## Entradas e saídas

Posicional dataset: phishing-pot, ubuntu-br ou debian-portuguese. --output=data/raw; --years aceita vários anos e usa 2023 2024 2025 por padrão. Saídas em subpastas da fonte, com resumos no stdout e progresso/avisos no logging.

## Dependências e integração

urllib, gzip, io, zipfile, shutil/pathlib e logging_utils. default.yaml configura Phishing Pot e Ubuntu-BR como external; Debian é alternativa exploratória não configurada ali.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `argparse`, `gzip`, `io`, `logging`, `pathlib`, `shutil`, `tcc_phishing.logging_utils`, `typing`, `urllib.error`, `urllib.request`, `zipfile`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `download(url: str) -> bytes` | Baixa recurso público e devolve bytes. |
| `safe_target(root: Path, relative: str) -> Path` | Resolve destino e recusa caminhos fora da raiz permitida. |
| `fetch_phishing_pot(output: Path) -> None` | Baixa ZIP e extrai arquivos EML por caminhos validados. |
| `_fetch_monthly(url: str, target: Path) -> bool` | Baixa gzip mensal e grava MBOX, tolerando HTTP 404. |
| `fetch_ubuntu(output: Path, years: list[int]) -> None` | Percorre anos/meses de Ubuntu-BR e baixa arquivos existentes. |
| `fetch_debian(output: Path, years: list[int]) -> None` | Percorre anos/meses da lista Debian em português. |
| `main() -> None` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Parâmetros declarados

Na CLI com subcomandos, consulte `<comando> --help` para identificar a quais comandos cada opção pertence. Valores repetidos na tabela pertencem a parsers distintos.

| Opção/posicional | Definição atual |
|---|---|
| `dataset` | `choices=['phishing-pot', 'ubuntu-br', 'debian-portuguese']` |
| `--output` | `type=Path; default=Path('data/raw')` |
| `--years` | `nargs='+'; type=int; default=[2023, 2024, 2025]` |

## Falhas, limites e reexecução

safe_target impede saída da raiz ao extrair. HTTP 404 mensal é ausência tolerada; outras falhas interrompem. Arquivos iguais podem ser sobrescritos e arquivos antigos não são limpos. Download não valida idioma, rótulo, licença ou independência. 620 EMLs locais não comprovam coleta completa.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python scripts/download_public_data.py --help
python scripts/download_public_data.py ubuntu-br --years 2023 2024 2025 --output .cache/fontes-externas
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
