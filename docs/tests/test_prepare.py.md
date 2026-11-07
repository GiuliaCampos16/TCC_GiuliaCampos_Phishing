# tests/test_prepare.py

Garante que campanhas não cruzem splits e que CSV respeite mapeamento de assunto/data/ID.

[Código/arquivo original](../../tests/test_prepare.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Agrupa exemplos artificiais e verifica splits; cria CSV em tmp_path e lê por iter_source.

## Entradas e saídas

Entradas: exemplos artificiais definidos no teste e fixtures pytest quando utilizadas. Saídas: asserts e, quando necessário, arquivos em tmp_path; não altera dados reais.

## Dependências e integração

pytest e módulo prepare.py; dependências adicionais constam nos imports abaixo. Executar da raiz com o pacote instalado e extra dev.

Dependências internas detalhadas:

- [src/tcc_phishing/prepare.py](../src/tcc_phishing/prepare.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `pandas`, `pathlib`, `tcc_phishing.prepare`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `test_campaigns_never_cross_splits() -> None` | Confere que cada campanha fique em um único split. |
| `test_csv_source_uses_configured_subject_date_and_id(tmp_path: Path) -> None` | Confere leitura de colunas CSV mapeadas pela configuração. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha de contrato gera assertion/error do pytest. Aprovação comprova apenas os cenários testados, não valida rótulos reais nem resultados científicos.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_prepare.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
