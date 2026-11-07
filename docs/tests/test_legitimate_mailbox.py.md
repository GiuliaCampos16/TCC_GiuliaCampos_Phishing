# tests/test_legitimate_mailbox.py

Confere remoção de histórico citado e preservação de texto normal no importador.

[Código/arquivo original](../../tests/test_legitimate_mailbox.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Textos artificiais passam por strip_quoted_history; nenhum MBOX privado é aberto.

## Entradas e saídas

Entradas: exemplos artificiais definidos no teste e fixtures pytest quando utilizadas. Saídas: asserts e, quando necessário, arquivos em tmp_path; não altera dados reais.

## Dependências e integração

pytest e módulo scripts/prepare_legitimate_mailbox.py; dependências adicionais constam nos imports abaixo. Executar da raiz com o pacote instalado e extra dev.

Imports encontrados (incluindo opcionais/locais): `__future__`, `scripts.prepare_legitimate_mailbox`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `test_strips_quoted_reply_history() -> None` | Confere remoção de citações e histórico de resposta. |
| `test_keeps_regular_message_lines() -> None` | Confere preservação de linhas normais sem histórico citado. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha de contrato gera assertion/error do pytest. Aprovação comprova apenas os cenários testados, não valida rótulos reais nem resultados científicos.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_legitimate_mailbox.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
