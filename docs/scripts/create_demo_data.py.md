# scripts/create_demo_data.py

Gera 36 mensagens EML sintéticas para validar o encadeamento do software.

[Código/arquivo original](../../scripts/create_demo_data.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

main recebe destino, percorre duas listas fixas com 18 mensagens por classe e chama write_eml. Cada EML recebe cabeçalhos, corpo e resultados sintéticos de autenticação. URLs usam domínio reservado example.invalid.

## Entradas e saídas

Entrada: --output, padrão data/demo/raw. Saída: pastas legitimate/phishing com message-XX.eml; resumo em stdout e logs de execução/quantidade.

## Dependências e integração

email.message/pathlib/argparse e logging_utils do pacote instalado. É o primeiro passo da demo descrita em configs/demo.yaml; não consome dados reais.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `argparse`, `email.message`, `logging`, `pathlib`, `tcc_phishing.logging_utils`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `write_eml(path: Path, subject: str, body: str, index: int, phishing: bool) -> None` | Cria mensagem MIME sintética e grava bytes EML. |
| `main() -> None` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Parâmetros declarados

Na CLI com subcomandos, consulte `<comando> --help` para identificar a quais comandos cada opção pertence. Valores repetidos na tabela pertencem a parsers distintos.

| Opção/posicional | Definição atual |
|---|---|
| `--output` | `type=Path; default=Path('data/demo/raw')` |

## Falhas, limites e reexecução

Cria diretórios e sobrescreve EMLs de mesmo nome, sem limpar arquivos extras do destino. Falhas propagam e são registradas no entrypoint. Dados e métricas da demo não são resultados científicos.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python scripts/create_demo_data.py
python scripts/create_demo_data.py --output .cache/exemplo/raw
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
