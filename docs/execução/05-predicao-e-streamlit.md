# 05 — Usar um modelo salvo

[Índice](README.md) · Anterior: [04 — Resultados](04-resultados-e-comparacoes.md) · Próximo: [06 — BERTimbau](06-bertimbau.md)

**Objetivo:** classificar texto ou EML pelo terminal e pela interface. Pré-requisito: possuir um artefato `.joblib` treinado no guia 03 ou um modelo demo existente. Não é necessário treinar a cada classificação.

## 1. Escolher o artefato

```powershell
$Python = ".\.venv\Scripts\python.exe"
$Execucao = "execucao-01"
$Modelos = "artifacts/execucoes/$Execucao/principal"

Test-Path "$Modelos/svm.joblib"
```

Se retornar `False`, treine esse modelo ou selecione outro existente. Para uma experiência sem treino novo, `artifacts/demo-nb.joblib` está disponível no estado local conferido; seus resultados são apenas de demonstração.

O caminho aponta ao modelo binário, não ao `.joblib.json`, `metrics.json` ou diretório de relatórios. Carregue somente arquivos de origem confiável.

## 2. Classificar uma frase artificial

```powershell
& $Python -m tcc_phishing predict --model "$Modelos/svm.joblib" --text "Confirme sua senha imediatamente"
```

A saída JSON contém `classe`, `probabilidade_phishing` e `aviso`. A frase é artificial. O valor numérico depende do modelo treinado: não há uma probabilidade científica fixa prometida aqui. O limiar padrão dos artefatos é `0.5`; a probabilidade é referente a phishing, mesmo quando a classe final é legítima.

Esse comando mostra a resposta no terminal e registra andamento nos logs. Ele não cria `predictions.csv` nem calcula recall/F1 de uma entrada sem rótulo. Para avaliar desempenho, use o guia 04.

## 3. Classificar um arquivo EML

Adapte o caminho abaixo para uma mensagem que você está autorizado a analisar:

```powershell
$Mensagem = 'C:\caminho\para\mensagem.eml'
Test-Path $Mensagem
& $Python -m tcc_phishing predict --model "$Modelos/svm.joblib" --eml $Mensagem
```

`$Mensagem` é um marcador até você substituí-lo. Informe **um** de `--text` ou `--eml`, não ambos. O parser lê assunto/corpo e estrutura sem abrir links ou executar anexos; os sinais técnicos são extraídos antes do mascaramento. A CLI não altera o EML original. Anonimização automática não garante remoção de toda informação pessoal.

## 4. Abrir a interface local

Se ainda não instalou o extra:

```powershell
& $Python -m pip install -e ".[app]"
& $Python -m streamlit run streamlit_app.py
```

Abra no navegador o endereço mostrado pelo Streamlit. No campo lateral **Artefato do modelo**, informe o caminho realmente existente, por exemplo:

```text
artifacts/execucoes/execucao-01/principal/svm.joblib
```

O padrão da interface é `artifacts/svm.joblib`, que não corresponde aos caminhos versionados destes guias. Para demo, use `artifacts/demo-nb.joblib`. Escolha texto ou upload EML e clique em **Analisar**. O resultado aparece na página; a interface não treina o modelo nem cria um relatório de avaliação por clique. Para encerrar o servidor local, use `Ctrl+C` no terminal.

## Modelos suportados e limites

`predict` e Streamlit carregam artefatos joblib produzidos por `train`, incluindo variantes técnicas/híbridas. Para estes últimos, releia as limitações do guia 07 e forneça entradas com os campos de que o modelo depende.

**Eles não carregam diretamente o diretório BERTimbau nem arquivos GGUF.** BERT dispõe de `evaluate-bert` e da função Python `predict_bert_frame`; Qwen é acessado por `evaluate-llm`. Usar essas interfaces em mensagens novas exigiria código próprio além dos comandos atuais.

Uma classificação isolada é uma saída experimental, não comprovação de fraude ou de segurança. A entrada pode conter dados privados; não publique mensagens, capturas ou relatórios sem a revisão apropriada.

**Sucesso:** JSON no terminal ou classe/probabilidade na interface, usando o artefato escolhido. Repetir uma predição não substitui o modelo nem o EML, mas acrescenta logs. Se o modelo não for encontrado, confira o caminho e a raiz do terminal antes de treinar novamente.

Implementação: [inferência](../src/tcc_phishing/inference.py.md), [parser](../src/tcc_phishing/email_parser.py.md), [Streamlit](../streamlit_app.py.md), [CLI](../src/tcc_phishing/cli.py.md).
