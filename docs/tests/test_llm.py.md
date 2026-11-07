# tests/test_llm.py

Valida extração de JSON com prefixo e rejeição de classe desconhecida, sem carregar LLM.

[Código/arquivo original](../../tests/test_llm.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Strings de respostas sintéticas são interpretadas; uma classe inválida deve produzir ValueError.

## Entradas e saídas

Entradas: exemplos artificiais definidos no teste e fixtures pytest quando utilizadas. Saídas: asserts e, quando necessário, arquivos em tmp_path; não altera dados reais.

## Dependências e integração

pytest e módulo llm_model.py; dependências adicionais constam nos imports abaixo. Executar da raiz com o pacote instalado e extra dev.

Dependências internas detalhadas:

- [src/tcc_phishing/llm_model.py](../src/tcc_phishing/llm_model.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `pytest`, `tcc_phishing.llm_model`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `test_parses_json_even_with_prefix() -> None` | Confere extração de JSON apesar de prefixo textual na resposta. |
| `test_rejects_unknown_class() -> None` | Exige ValueError para classe de resposta desconhecida. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha de contrato gera assertion/error do pytest. Aprovação comprova apenas os cenários testados, não valida rótulos reais nem resultados científicos.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_llm.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
