# TCC — Detecção de phishing em e-mails em português

Navegação: [TODO e evidências atuais](TODO.txt) · [Mapa de módulos e scripts](docs/AllModules.md) · [Convenções de código](docs/CONVENCOES.md).

Para executar o projeto pela primeira vez, comece pelos [guias de execução](docs/execução/README.md): ambiente, corpus atual, modelos na CPU, resultados, interface e caminhos opcionais de BERTimbau, Qwen e recriação dos dados.

**Revisão de 07/11/2026:** os dados locais já incluem os 300 legítimos finalizados e um corpus com 597 mensagens. O TODO registra as diferenças em relação às instruções históricas de 02/10 abaixo; consulte-o antes de repetir etapas que sobrescrevem dados.

Código experimental e texto inicial da monografia **Detecção de phishing em
e-mails em português: uma comparação entre métodos clássicos e BERTimbau**.
O protocolo principal compara Naive Bayes, Regressão Logística, SVM linear e
BERTimbau. Modelos técnicos/híbridos e Qwen existem no código, mas são
exploratórios e não fazem parte dos resultados exigidos no TCC atual.

**Próximo passo (07/11/2026):** auditar o corpus já existente, suas exclusões e
campanhas, resolver a meta de phishing (297 após filtros) e congelar o protocolo
antes do treinamento científico. A base legítima final tem 300 mensagens e o
corpus principal tem 597. Os comandos de preparação abaixo documentam o fluxo;
reexecutá-los pode sobrescrever trabalho já revisado.

A refatoração técnica dos sete grupos foi concluída com tipos explícitos,
blocos de controle expandidos, logging e documentação por módulo. Para verificar
alterações, instale o extra `dev` e execute `python -m pytest` e `python -m mypy`.
O extra `presentation` instala Pillow; `data` inclui openpyxl e Jinja2. XeLaTeX,
BibTeX, pdftoppm e fontes Arial precisam estar disponíveis no sistema para gerar
os materiais acadêmicos. Os geradores aceitam `--source-dir`, `--output-dir` e
`--font-dir`; consulte `--help` e as páginas individuais antes de executá-los.

## O que cada etapa produz

```text
RNP (phishing) + legítimos revisados -> prepare -> corpus.csv
                                               -> train -> modelo .joblib
corpus.csv + modelo -> evaluate -> métricas, predições, erros
texto ou .eml + modelo -> predict ou Streamlit -> classificação
```

Os arquivos em `data/raw/`, `data/private/`, `data/demo/`, `data/processed/`,
`artifacts/` e `reports/generated/` não entram no Git. **Isso não impede que o
OneDrive sincronize arquivos guardados neste projeto.** O MBOX, os CSVs
processados, modelos e relatórios podem conter informações pessoais mesmo após
anonimização; não os publique nem os envie a terceiros. O parser não visita
links, não executa JavaScript e não lê o conteúdo de anexos.

Todos os comandos abaixo devem ser executados em um PowerShell aberto na **raiz
do projeto**. O ambiente exige Python 3.10 ou mais recente.

## 1. Instalar e testar

Neste computador, use o Python instalado de fato, pois o comando `python` fora
do ambiente virtual pode apontar para o atalho da Microsoft Store:

```powershell
& 'C:\Users\giuli\AppData\Local\Python\bin\python.exe' -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[app,dev,data,presentation]"
python -m pytest -q
python -m mypy
```

Se o ambiente já existir, basta ativá-lo. O extra `data` instala `openpyxl`,
necessário para **gerar** a planilha XLSX da RNP; o treinamento usa o CSV.
`python -m tcc_phishing --help` lista os comandos disponíveis. Após a ativação,
`tcc-phishing` é um atalho equivalente a `python -m tcc_phishing`.

## 2. Fazer uma demonstração sem dados pessoais

Esta etapa testa o encadeamento do software. Reexecutá-la recria os arquivos
da demonstração; **as métricas sintéticas não são resultados científicos**.

```powershell
python scripts/create_demo_data.py
python -m tcc_phishing prepare --config configs/demo.yaml
python -m tcc_phishing train --data data/demo/corpus.csv --model nb --output artifacts/demo-nb.joblib
python -m tcc_phishing evaluate --data data/demo/corpus.csv --model artifacts/demo-nb.joblib --output reports/generated/demo-nb --bootstrap 100
python -m tcc_phishing predict --model artifacts/demo-nb.joblib --text "Confirme sua senha imediatamente"
```

Para testar a interface com esse modelo, execute
`streamlit run streamlit_app.py -- --models-dir "artifacts"` e escolha
`demo-nb.joblib` no seletor **Modelo**.

## 3. Preparar uma coleção de e-mails legítimos

**Estado atual:** esta etapa já foi executada para a coleção existente. As instruções abaixo servem para uma nova coleção ou reprocessamento deliberado; não é necessário repetir `scan` ou `finalize` agora.

A coleta textual da RNP já produziu 300 registros em `data/raw/rnp/rnp.csv`.
**Não reexecute** `scripts/collect_rnp_catalog.py` sem desejar uma nova coleta:
ele sobrescreve os arquivos existentes. O MBOX legítimo foi exportado para
`C:\Users\giuli\Downloads\takeout-20261002T161019Z-1-001\Takeout\Mail\TCC_Legítmos.mbox`.
O `scan` já gerou `data/private/legitimos/legitimos_candidatos.csv`; não há
necessidade de repeti-lo agora. Detalhes das fontes estão em
[data/README.md](data/README.md).

A pesquisadora confirmou que revisou os textos e autorizou marcar
`revisado_privacidade=1` em todas as linhas. Isso **não** altera a seleção:
somente as 300 linhas com `status_preparo=candidato` e `incluir=1` entrarão no
CSV final. Se alguma mensagem for modificada ou substituída, confira novamente
se não restaram nomes, endereços, telefones, identificadores, conteúdo íntimo
ou outros dados que não devem entrar no estudo. Mantenha exatamente 300 linhas
candidatas com `incluir=1` para este protocolo.

Confira a quantidade pronta para finalizar:

```powershell
$rows = Import-Csv 'data/private/legitimos/legitimos_candidatos.csv'
@($rows | Where-Object { $_.status_preparo -eq 'candidato' -and $_.incluir -eq '1' -and $_.revisado_privacidade -eq '1' }).Count
```

O resultado conferido agora é **300**. Gere o arquivo final; o programa
recusará uma quantidade diferente e não seleciona automaticamente as primeiras
300 linhas.

```powershell
python scripts/prepare_legitimate_mailbox.py finalize
```

Isso cria `data/private/legitimos/legitimos.csv`, com `label=0`, no caminho já
configurado em `configs/default.yaml`. Mantenha o MBOX e as planilhas privados.

## 4. Decidir sobre as fontes externas e preparar o corpus

O núcleo do estudo precisa da RNP e dos legítimos revisados. Phishing Pot e
Ubuntu-BR são **fontes externas opcionais**, não entram no treinamento; confira
licenças, rótulos, idioma e período antes de usá-las. Se optar por baixá-las,
faça isso **antes** de fixar o corpus experimental:

```powershell
python scripts/download_public_data.py phishing-pot
python scripts/download_public_data.py ubuntu-br --years 2023 2024 2025
```

Os caminhos dessas quatro fontes já constam em `configs/default.yaml`. Fontes
ausentes geram aviso e são ignoradas. Confira os caminhos antes de prosseguir;
as fontes principais precisam fornecer as duas classes. O `prepare` filtra
mensagens curtas e não portuguesas, remove duplicatas exatas, agrupa mensagens
semelhantes **dentro da base principal** e separa campanhas inteiras em treino,
validação e teste. A meta de 300 por classe gera **aviso**, não bloqueia a
execução. Audite a quantidade final: os 300 arquivos de origem podem resultar
em menos de 300 linhas por classe após os filtros.

```powershell
python -m tcc_phishing prepare --config configs/default.yaml
python -c "import pandas as pd; d=pd.read_csv('data/processed/corpus.csv'); print(pd.crosstab(d['split'],d['label'])); m=d[d['split']!='external']; print('Campanhas principais em mais de um split:',int((m.groupby('campaign_id')['split'].nunique()>1).sum()))"
```

Não trate o teste externo como independente antes de verificar também se há
templates muito semelhantes **entre** as fontes principais e externas. O código
atual não faz esse agrupamento cruzado. Como a classe phishing vem da RNP e a
legítima de uma coleção privada, também há risco de o modelo reconhecer a
**fonte** em vez da fraude. Depois de auditar rótulos, idioma,
campanhas e tamanhos, congele o corpus e o protocolo antes de consultar o teste
para tirar conclusões.

## 5. Treinar e avaliar os modelos clássicos

O código atual ajusta NB, Regressão Logística e SVM usando as linhas de
`train` **e** `validation`; `test` permanece fora do ajuste. O BERTimbau usa
`train` para ajuste e `validation` para escolher o checkpoint. Registre essa
diferença de uso dos dados ao comparar os modelos e discuta o protocolo final
com o orientador antes de publicar conclusões.

Depois de congelar o protocolo, execute:

```powershell
python -m tcc_phishing train --data data/processed/corpus.csv --model nb --output artifacts/nb.joblib
python -m tcc_phishing train --data data/processed/corpus.csv --model logreg --output artifacts/logreg.joblib
python -m tcc_phishing train --data data/processed/corpus.csv --model svm --output artifacts/svm.joblib

python -m tcc_phishing evaluate --data data/processed/corpus.csv --model artifacts/nb.joblib --output reports/generated/real/test/nb
python -m tcc_phishing evaluate --data data/processed/corpus.csv --model artifacts/logreg.joblib --output reports/generated/real/test/logreg
python -m tcc_phishing evaluate --data data/processed/corpus.csv --model artifacts/svm.joblib --output reports/generated/real/test/svm
```

Cada avaliação grava `metrics.json`, `predictions.csv`, `errors.csv` e uma
matriz de confusão. As predições e os erros incluem texto das mensagens:
trate-os como privados. As métricas principais são recall e F1 da classe
phishing (`label=1`); o programa também calcula precisão, macro-F1, PR-AUC,
acurácia balanceada, intervalos bootstrap e visões balanceada/de estresse de
13%. Os 13% são uma simulação, **não** uma prevalência medida.

Compare modelos no mesmo teste pelo McNemar e gere uma tabela que leia
**somente** os relatórios reais, nunca os de `demo-*`:

```powershell
python -m tcc_phishing compare --first reports/generated/real/test/nb/predictions.csv --second reports/generated/real/test/svm/predictions.csv
python scripts/build_results_table.py --reports reports/generated/real/test --output reports/generated/real/results_table.csv --latex reports/generated/real/results_table.tex
```

Se houver mensagens externas após o `prepare`, avalie cada fonte separadamente
no relatório. A combinação das fontes externas é apenas exploratória, pois
fonte e classe podem estar confundidas:

```powershell
python -m tcc_phishing evaluate --data data/processed/corpus.csv --model artifacts/svm.joblib --split external --output reports/generated/real/external/svm
```

Para examinar padrões persuasivos e ações solicitadas, o comando abaixo gera
uma amostra de phishing de `test` e `external` para anotação humana. Ele gera
**até** 100 linhas, não inventa exemplos se houver menos disponíveis:

```powershell
python -m tcc_phishing review-sample --data data/processed/corpus.csv --output reports/generated/real/revisao_padrao.csv --size 100
```

## 6. Usar o classificador e a interface

Com um modelo clássico treinado, classifique um texto ou um `.eml` sem abrir
links nem anexos. O resultado é experimental e não substitui análise humana:

```powershell
python -m tcc_phishing predict --model artifacts/svm.joblib --text "Atualize sua conta agora"
python -m tcc_phishing predict --model artifacts/svm.joblib --eml 'caminho\mensagem.eml'
streamlit run streamlit_app.py -- --models-dir "artifacts"
```

Para listar somente os modelos das rodadas dos guias de execução, use
`--models-dir "artifacts/execucoes"` ou inicie a interface sem esse argumento.

## 7. BERTimbau, depois do corpus auditado

O fine-tuning requer as dependências opcionais e é recomendado em GPU. O código
existe, mas o experimento científico ainda **não foi executado**. Em um ambiente
com acesso **autorizado** ao corpus processado:

```powershell
python -m pip install -e ".[bert]"
python -m tcc_phishing train-bert --data data/processed/corpus.csv --output artifacts/bertimbau --epochs 3 --batch-size 8 --gradient-accumulation 2
python -m tcc_phishing evaluate-bert --data data/processed/corpus.csv --model artifacts/bertimbau --output reports/generated/real/test/bertimbau
```

No Colab, a instalação e os caminhos são diferentes; consulte
[notebooks/README.md](notebooks/README.md). **O corpus processado contém textos
privados**: não o envie ao Colab, Drive ou repositório sem decidir antes como
proteger e autorizar esse processamento. O notebook contém um endereço de
repositório a substituir, não uma publicação pronta.

## Funcionalidades exploratórias e limites

O CLI também oferece `train --model technical`, `train --model hybrid` e
`evaluate-llm`. Esses comandos **não** integram o protocolo principal. A RNP
fornece transcrições sem cabeçalhos ou HTML completos; por isso muitos atributos
técnicos são indisponíveis e uma comparação técnica/híbrida nesse corpus seria
enganosa. Qwen exige instalação e recursos adicionais e ficou para trabalho
futuro. Use `python -m tcc_phishing <comando> --help` para consultar parâmetros.

O [guia de estudo](GUIA_DE_ESTUDO.md) explica as decisões metodológicas. O
texto da monografia está em `monografia/`; resultados definitivos só devem ser
inseridos após auditoria, treinamento e avaliação reproduzíveis.
