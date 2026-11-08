# 03 — Treinar e avaliar NB, regressão logística e SVM

[Índice](README.md) · Anterior: [02 — Dados atuais](02-dados-atuais.md) · Próximo: [04 — Resultados](04-resultados-e-comparacoes.md)

**Objetivo:** transformar o corpus atual em três modelos salvos e relatórios comparáveis. Pré-requisitos: ambiente instalado e corpus conferido. Não exige GPU. Os comandos abaixo ainda precisam ser executados por você; não há modelos reais previamente treinados nesta documentação.

Para explorar o funcionamento, identifique a execução como preliminar. Para resultados definitivos, congele primeiro o protocolo descrito no guia 02. Avalie o teste depois das decisões de método, sem repetir ajustes guiados pelo seu resultado.

## 1. Definir a rodada

Execute na raiz, mesmo se tiver acabado de abrir um terminal novo:

```powershell
$Python = ".\.venv\Scripts\python.exe"
$Execucao = "execucao-01"
$Corpus = "data/processed/corpus.csv"
$Modelos = "artifacts/execucoes/$Execucao/principal"
$Resultados = "reports/generated/execucoes/$Execucao/principal"

New-Item -ItemType Directory -Force -Path $Modelos | Out-Null
New-Item -ItemType Directory -Force -Path $Resultados | Out-Null
Test-Path $Corpus
```

Se usou um corpus reconstruído, substitua `$Corpus` pelo arquivo registrado. Use esse mesmo corpus na avaliação. Para uma nova rodada, escolha outro `$Execucao`; para avaliar um modelo já treinado, mantenha o identificador anterior.

## 2. Treinar cada modelo

```powershell
& $Python -m tcc_phishing train --data $Corpus --model nb --output "$Modelos/nb.joblib" --seed 42
& $Python -m tcc_phishing train --data $Corpus --model logreg --output "$Modelos/logreg.joblib" --seed 42
& $Python -m tcc_phishing train --data $Corpus --model svm --output "$Modelos/svm.joblib" --seed 42
```

| Opção | Significado |
|---|---|
| `--data` | CSV preparado com texto, classe e split |
| `--model nb` | TF-IDF de palavras + Multinomial Naive Bayes |
| `--model logreg` | TF-IDF de palavras + regressão logística |
| `--model svm` | TF-IDF de palavras/caracteres + SVM linear calibrada |
| `--output` | Caminho do modelo que será salvo |
| `--seed 42` | Semente registrada na execução; manter o mesmo valor nas comparações planejadas |

O treino lê as linhas `train` e `validation`; na base atual são **507 mensagens**. As 90 de `test` permanecem fora do ajuste. O argumento `seed` não torna automaticamente determinísticas todas as operações de todas as bibliotecas: registre versões e ambiente ao comparar execuções.

Cada comando exibe logs de andamento e um JSON com metadados como `name`, `training_rows`, `classes` e `seed`. Isso confirma o treino e o conjunto utilizado; **não é a avaliação de desempenho**.

Saídas esperadas para NB, repetidas de forma equivalente nos outros modelos:

```text
artifacts/execucoes/execucao-01/principal/nb.joblib
artifacts/execucoes/execucao-01/principal/nb.joblib.json
```

O `.joblib` contém o classificador e a transformação de entrada; o `.json` descreve a execução. Carregue apenas modelos de origem confiável. Repetir o treino no mesmo caminho substitui o artefato anterior; o programa avisa e continua.

## 3. Avaliar no mesmo teste

```powershell
& $Python -m tcc_phishing evaluate --data $Corpus --model "$Modelos/nb.joblib" --split test --output "$Resultados/test/nb" --bootstrap 1000 --seed 42
& $Python -m tcc_phishing evaluate --data $Corpus --model "$Modelos/logreg.joblib" --split test --output "$Resultados/test/logreg" --bootstrap 1000 --seed 42
& $Python -m tcc_phishing evaluate --data $Corpus --model "$Modelos/svm.joblib" --split test --output "$Resultados/test/svm" --bootstrap 1000 --seed 42
```

`--model` agora recebe **o arquivo salvo**, não a opção `nb/logreg/svm`. `--split test` seleciona as 90 mensagens de teste. `--output` agora é uma pasta de relatórios. `--bootstrap 1000` calcula intervalos a partir de 1000 reamostragens, sem treinar novamente o modelo.

Para conferir apenas o encadeamento com menos reamostragens, você pode usar `--bootstrap 100` e outro destino, como `"$Resultados/checagem/nb"`. Registre essa escolha; não misture relatórios de checagem com os finais. Avaliar `--split validation` nos clássicos não constitui validação independente, pois esse conjunto entrou no ajuste atual.

## 4. Conferir os arquivos

```powershell
Get-ChildItem "$Modelos"
Get-ChildItem "$Resultados/test/nb"
Get-Content "$Resultados/test/nb/metrics.json" -Raw -Encoding UTF8
```

Para cada avaliação de teste, espere `metrics.json`, `predictions.csv`, `errors.csv` e `confusion_matrix.csv`. `rows` no relatório deve ser 90 se você manteve o corpus atual. A matriz é um CSV, não um gráfico gerado automaticamente. `errors.csv` pode conter apenas o cabeçalho se não houver erros.

Os programas geram essas saídas em UTF-8 diretamente; não é necessário redirecionar o JSON do terminal para criar `metrics.json`. Guardar apenas o resumo impresso não preserva as predições necessárias ao McNemar e à revisão dos erros.

**Sucesso:** os três artefatos existem e cada relatório contém as 90 predições do mesmo teste. Se houver erro de coluna, modelo ausente ou conjunto vazio, consulte o [guia 10](10-logs-e-problemas.md) antes de alterar dados ou parâmetros.

Implementação: [modelos](../src/tcc_phishing/models.py.md), [avaliação](../src/tcc_phishing/evaluation.py.md), [CLI](../src/tcc_phishing/cli.py.md).
