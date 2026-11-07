# tests/test_evaluation.py

Confere resumos externos de fontes só phishing e só legítimas.

[Código/arquivo original](../../tests/test_evaluation.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Um DataFrame sintético com duas fontes alimenta external_source_summary; compara tipo da avaliação, recall e taxa de falsos positivos. Não há teste direto de bootstrap neste arquivo.

## Entradas e saídas

Entradas: exemplos artificiais definidos no teste e fixtures pytest quando utilizadas. Saídas: asserts e, quando necessário, arquivos em tmp_path; não altera dados reais.

## Dependências e integração

pytest e módulo evaluation.py; dependências adicionais constam nos imports abaixo. Executar da raiz com o pacote instalado e extra dev.

Dependências internas detalhadas:

- [src/tcc_phishing/evaluation.py](../src/tcc_phishing/evaluation.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `pandas`, `tcc_phishing.evaluation`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `test_external_sources_are_reported_by_their_observable_error_type() -> None` | Confere recall de fonte só phishing e falsos positivos de fonte só legítima. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha de contrato gera assertion/error do pytest. Aprovação comprova apenas os cenários testados, não valida rótulos reais nem resultados científicos.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_evaluation.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
