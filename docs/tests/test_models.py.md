# tests/test_models.py

Confere treino, persistência e inferência de NB, regressão logística e híbrido em dados sintéticos.

[Código/arquivo original](../../tests/test_models.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

_corpus monta train/validation/test artificiais; os testes gravam em tmp_path, treinam/carregam e conferem classes/probabilidades. O híbrido também expõe probabilidades base.

## Entradas e saídas

Entradas: exemplos artificiais definidos no teste e fixtures pytest quando utilizadas. Saídas: asserts e, quando necessário, arquivos em tmp_path; não altera dados reais.

## Dependências e integração

pytest e módulo models.py; dependências adicionais constam nos imports abaixo. Executar da raiz com o pacote instalado e extra dev.

Dependências internas detalhadas:

- [src/tcc_phishing/models.py](../src/tcc_phishing/models.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `pandas`, `pathlib`, `tcc_phishing.models`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `_corpus() -> pd.DataFrame` | Monta corpus sintético com atributos para testar modelos. |
| `test_trains_saves_and_predicts_naive_bayes(tmp_path: Path) -> None` | Treina/carrega NB e valida classes e probabilidades no corpus artificial. |
| `test_trains_textual_logistic_regression(tmp_path: Path) -> None` | Treina/carrega regressão logística e valida probabilidades. |
| `test_trains_and_predicts_hybrid_without_in_sample_meta_features(tmp_path: Path) -> None` | Exercita treino híbrido e valida as probabilidades dos modelos base. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha de contrato gera assertion/error do pytest. Aprovação comprova apenas os cenários testados, não valida rótulos reais nem resultados científicos.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_models.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
