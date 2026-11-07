# tests/test_anonymize.py

Garante mascaramento dos identificadores comuns e normalização de números variáveis.

[Código/arquivo original](../../tests/test_anonymize.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Textos sintéticos com identificadores são mascarados; versões normalizadas devem coincidir.

## Entradas e saídas

Entradas: exemplos artificiais definidos no teste e fixtures pytest quando utilizadas. Saídas: asserts e, quando necessário, arquivos em tmp_path; não altera dados reais.

## Dependências e integração

pytest e módulo anonymize.py; dependências adicionais constam nos imports abaixo. Executar da raiz com o pacote instalado e extra dev.

Dependências internas detalhadas:

- [src/tcc_phishing/anonymize.py](../src/tcc_phishing/anonymize.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `tcc_phishing.anonymize`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `test_anonymizes_common_identifiers() -> None` | Confere substituição dos identificadores pessoais e nomes conhecidos por marcadores. |
| `test_normalization_collapses_variable_numbers() -> None` | Confere que números variáveis não distingam versões normalizadas da mensagem. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha de contrato gera assertion/error do pytest. Aprovação comprova apenas os cenários testados, não valida rótulos reais nem resultados científicos.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_anonymize.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
