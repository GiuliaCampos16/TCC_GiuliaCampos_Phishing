# tests/test_email_parser.py

Confere assunto MIME e extração de texto sem retornar o corpo de script do HTML no exemplo testado.

[Código/arquivo original](../../tests/test_email_parser.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Bytes EML sintéticos entram no parser; o teste compara assunto/corpo e ausência de conteúdo de script.

## Entradas e saídas

Entradas: exemplos artificiais definidos no teste e fixtures pytest quando utilizadas. Saídas: asserts e, quando necessário, arquivos em tmp_path; não altera dados reais.

## Dependências e integração

pytest e módulo email_parser.py; dependências adicionais constam nos imports abaixo. Executar da raiz com o pacote instalado e extra dev.

Dependências internas detalhadas:

- [src/tcc_phishing/email_parser.py](../src/tcc_phishing/email_parser.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `tcc_phishing.email_parser`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `test_parser_decodes_subject_and_does_not_return_script_as_text() -> None` | Confere assunto MIME e exclusão do corpo de script no exemplo HTML. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha de contrato gera assertion/error do pytest. Aprovação comprova apenas os cenários testados, não valida rótulos reais nem resultados científicos.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_email_parser.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
