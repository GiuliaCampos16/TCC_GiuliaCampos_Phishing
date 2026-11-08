# 04 — Ler resultados e comparar modelos

[Índice](README.md) · Anterior: [03 — Modelos clássicos](03-modelos-classicos.md) · Próximo: [05 — Predição e Streamlit](05-predicao-e-streamlit.md)

**Objetivo:** transformar relatórios de avaliação em observações verificáveis. Pré-requisito: concluir as avaliações do guia 03, usando o mesmo corpus/teste. Entradas: relatórios e predições; saídas adicionais: comparação impressa, tabela CSV/LaTeX e amostra de revisão.

## 1. Reabrir a execução

```powershell
$Python = ".\.venv\Scripts\python.exe"
$Execucao = "execucao-01"
$Corpus = "data/processed/corpus.csv"
$Modelos = "artifacts/execucoes/$Execucao/principal"
$Resultados = "reports/generated/execucoes/$Execucao/principal"
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$env:PYTHONIOENCODING = "utf-8"

Test-Path "$Resultados/test/nb/metrics.json"
```

Se o teste de caminho retornar `False`, confira o identificador e execute a avaliação anterior. Não crie um JSON vazio para contornar a ausência do relatório.

## 2. Entender os quatro arquivos

| Arquivo | O que contém e como usar |
|---|---|
| `metrics.json` | Modelo, split, quantidade, métricas, intervalos e visões adicionais quando aplicáveis |
| `predictions.csv` | Uma linha por mensagem avaliada, com `record_id`, `label`, `prediction` e `probability_phishing`, além de campos do corpus |
| `errors.csv` | Somente linhas em que a classe prevista difere do rótulo real |
| `confusion_matrix.csv` | Contagens de acertos/erros por classe no teste clássico; BERT também a grava nas avaliações não externas |

O código atual gera esses arquivos ao avaliar. Relatórios demo antigos já existentes podem ter menos arquivos/chaves, pois foram produzidos por versões anteriores. Consulte uma saída nova em outro destino se precisar conferir o comportamento atual.

```powershell
Get-Content "$Resultados/test/nb/metrics.json" -Raw -Encoding UTF8
Get-Content "$Resultados/test/nb/confusion_matrix.csv" -Encoding UTF8
```

Em CSVs, `0` significa legítimo e `1` phishing, tanto em `label` quanto em `prediction`. Na matriz, linhas são classes reais e colunas são previsões. A célula `real_phishing` / `previsto_legitimo` conta **falsos negativos**; `real_legitimo` / `previsto_phishing` conta falsos positivos.

Para abrir CSV em uma planilha, importe como UTF-8 com delimitador vírgula. Preserve IDs como texto. `predictions.csv` e `errors.csv` podem conter assunto/corpo: são arquivos privados, não anexos públicos do trabalho.

## 3. Interpretar as métricas

| Campo em `metrics` | Pergunta respondida |
|---|---|
| `recall_phishing` | Dos golpes reais, quantos foram detectados? |
| `precision_phishing` | Dos alertas de phishing, quantos eram golpes? |
| `f1_phishing` | Como precisão e recall se equilibram? |
| `macro_f1` | Como as duas classes se saem recebendo o mesmo peso? |
| `pr_auc` | Como a ordenação por probabilidade equilibra precisão e recall? |
| `balanced_accuracy` | Qual a média do acerto por classe? |
| `accuracy` | Qual a proporção total de acertos? |

As métricas estão entre 0 e 1 quando definidas; multiplique por 100 para porcentagem. Uma métrica pode aparecer como `NaN` quando não é definida para aquele conjunto. Não interprete isso como zero. A matriz mostra os números absolutos que ajudam a entender uma porcentagem.

`confidence_intervals_95` contém limites `lower`/`upper` de intervalos bootstrap. Um intervalo largo indica incerteza maior. O bootstrap reamostra previsões já produzidas; não são 1000 treinamentos nem substitui repetição experimental com diferentes seeds.

`balanced_view` é uma visão amostrada com classes equilibradas. `stress_13_percent` simula outra proporção de phishing. As duas usam subconjuntos do teste; não são novas bases independentes. **13% não é prevalência medida no mundo real.**

## 4. Ler erros sem imprimir o conteúdo das mensagens

```powershell
@'
import sys
from pathlib import Path
import pandas as pd

report_directory: Path = Path(sys.argv[1])
predictions: pd.DataFrame = pd.read_csv(report_directory / "predictions.csv")
false_negatives: pd.DataFrame = predictions[
    (predictions["label"] == 1) & (predictions["prediction"] == 0)
]
false_positives: pd.DataFrame = predictions[
    (predictions["label"] == 0) & (predictions["prediction"] == 1)
]

print("Avaliadas:", len(predictions))
print("Falsos negativos:", len(false_negatives))
print("Falsos positivos:", len(false_positives))
'@ | & $Python - "$Resultados/test/nb"
```

Depois faça a leitura humana dos casos no arquivo privado. Registre hipóteses e limitações sem modificar o modelo com base nesse teste e continuar tratando-o como independente.

## 5. Comparar erros com McNemar

Antes, confirme IDs únicos, mesmo conjunto de IDs e mesmos rótulos. O código atual usa a interseção dos CSVs; uma diferença de cobertura pode passar despercebida se você olhar apenas o valor-p.

```powershell
@'
import sys
import pandas as pd

first: pd.DataFrame = pd.read_csv(sys.argv[1])
second: pd.DataFrame = pd.read_csv(sys.argv[2])
assert first["record_id"].is_unique
assert second["record_id"].is_unique
assert set(first["record_id"]) == set(second["record_id"])

first_labels: pd.Series = first.set_index("record_id")["label"].sort_index()
second_labels: pd.Series = second.set_index("record_id")["label"].sort_index()
assert first_labels.equals(second_labels)
print("Cobertura e rótulos coincidem:", len(first))
'@ | & $Python - "$Resultados/test/nb/predictions.csv" "$Resultados/test/svm/predictions.csv"

& $Python -m tcc_phishing compare --first "$Resultados/test/nb/predictions.csv" --second "$Resultados/test/svm/predictions.csv"
```

O resultado aparece em JSON no terminal: `n`, acertos exclusivos de cada modelo, `discordant` e `p_value_two_sided`. A CLI `compare` **não possui `--output` e não grava arquivo automaticamente**. `n` deve ser 90 no corpus atual. Valor-p não mede tamanho da vantagem nem transforma uma comparação exploratória em confirmatória; interprete junto das métricas e comparações planejadas.

Para guardar a mesma comparação em UTF-8:

```powershell
@'
import json
import sys
from pathlib import Path
from tcc_phishing.evaluation import mcnemar_exact

first_path: str = sys.argv[1]
second_path: str = sys.argv[2]
output: Path = Path(sys.argv[3])
comparison: dict[str, float | int] = mcnemar_exact(first_path, second_path)
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(comparison, ensure_ascii=False, indent=2), encoding="utf-8")
print(output)
'@ | & $Python - "$Resultados/test/nb/predictions.csv" "$Resultados/test/svm/predictions.csv" "$Resultados/comparacao-nb-svm.json"
```

O bloco de gravação substitui esse JSON se repetido. Para incluir BERT no McNemar, use seu `predictions.csv` obtido com exatamente o mesmo teste. Não misture predições de demo, corpora diferentes ou subconjuntos LLM com falhas.

## 6. Gerar tabela CSV e LaTeX

```powershell
& $Python scripts/build_results_table.py --reports "$Resultados/test" --output "$Resultados/tabela-modelos.csv" --latex "$Resultados/tabela-modelos.tex"
```

O script agrega os `metrics.json` com chave `metrics` nessa árvore. Use a pasta **principal/test**, e não `reports/generated` inteiro, para evitar incluir demonstrações ou rodadas diferentes. Se BERT já estiver em `test/bertimbau`, será incluído. Os relatórios externos e LLM não entram automaticamente nessa tabela. A saída LaTeX requer Jinja2, fornecido pelo extra `data`.

A tabela resume precisão, recall/F1 de phishing, macro-F1, PR-AUC e acurácia balanceada. Intervalos e matrizes continuam nos relatórios originais. Os dois destinos são substituídos em reexecução, com aviso.

## 7. Avaliação externa: somente depois de existir no corpus

Atualmente há **zero linhas externas**. Baixar EMLs não altera o CSV já preparado. Para incorporar fontes externas a outro corpus, siga o guia 08, audite idioma/rótulos/período e sobreposição de campanhas e selecione esse CSV em `$Corpus`.

Após conferir que ele possui linhas `external` e que as fontes principais correspondem ao protocolo do modelo:

```powershell
& $Python -m tcc_phishing evaluate --data $Corpus --model "$Modelos/svm.joblib" --split external --output "$Resultados/external/svm" --bootstrap 1000 --seed 42
```

Com o corpus atual, esse comando falhará por conjunto vazio: é uma condição conhecida, não um motivo para incluir teste externo no treino. Em corpus apropriado, veja `external_by_source`: fonte só phishing permite recall; fonte só legítima permite taxa de falsos positivos/especificidade. Métricas combinadas são exploratórias. Não espere a mesma estrutura de métricas/intervalos/matriz do teste principal.

## 8. Amostra para anotação humana

```powershell
& $Python -m tcc_phishing review-sample --data $Corpus --output "$Resultados/revisao-padroes.csv" --size 100 --seed 42
```

No corpus atual, existem **45 phishing em `test` e nenhum em `external`**: o comando produzirá 45 linhas. `--size 100` é um limite, não uma promessa. Preencha `humano_*` com `0`/`1` após revisar persuasão/ação e registre observações. Os indicadores automáticos não são anotações confirmadas. A exigência de revisão de pelo menos 100 mensagens continua pendente; essa amostra sozinha não a cumpre. Guarde uma cópia anotada em outro nome, pois repetir o comando substitui o arquivo.

Implementação: [avaliação](../src/tcc_phishing/evaluation.py.md), [tabelas](../scripts/build_results_table.py.md), [padrões](../src/tcc_phishing/patterns.py.md), [CLI](../src/tcc_phishing/cli.py.md).
