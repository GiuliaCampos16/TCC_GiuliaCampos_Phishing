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

### Obter uma mensagem pelo Gmail

O arquivo deve ser exportado do serviço ou cliente de e-mail. O projeto recebe o `.eml` já salvo; ele não acessa sua conta Gmail para fazer o download.

No Gmail pelo navegador do computador:

1. Entre na sua conta e abra a mensagem que deseja analisar.
2. Use o menu **Mais** (três pontos) da própria mensagem.
3. Selecione **Fazer o download da mensagem**.
4. Localize o arquivo `.eml` salvo pelo navegador e confira seu nome e caminho.

Esse é o procedimento descrito na [ajuda oficial do Gmail](https://support.google.com/mail/answer/9261412?hl=pt-BR), consultada em 08/11/2026. O download já fornece o formato EML, sem uma conversão adicional no projeto. Para analisá-lo aqui, basta selecionar o arquivo no Streamlit ou informar seu caminho à CLI; não é necessário instalar outro cliente de e-mail.

O `.eml` pode guardar cabeçalhos, textos e anexos com dados pessoais. Se escolher armazená-lo dentro do projeto, use uma pasta privada, como `data/private/mensagens-teste/`, que é ignorada pelo Git; isso não impede sincronização pelo OneDrive. Renomear um texto ou PDF para `.eml` não preserva a estrutura original da mensagem.

### Informar o arquivo à CLI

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
& $Python -m streamlit run streamlit_app.py -- --models-dir "artifacts/execucoes"
```

Abra no navegador o endereço mostrado pelo Streamlit. Na barra lateral, escolha um arquivo no seletor **Modelo**. A interface procura arquivos `.joblib` em toda a pasta indicada, incluindo suas subpastas. O caminho relativo distingue modelos de rodadas diferentes, como `execucao-01/principal/nb.joblib` e `execucao-02/principal/nb.joblib`.

Escolha **Texto** ou **Arquivo .eml**, forneça uma mensagem e clique em **Analisar**. O aplicativo carrega o modelo selecionado nesse momento e mostra a classe prevista e a probabilidade de phishing. Para experimentar outro modelo, troque a seleção e clique novamente em **Analisar**. Para encerrar o servidor local, use `Ctrl+C` no terminal.

`--models-dir` indica a pasta de busca. Sem essa opção, o aplicativo usa `artifacts/execucoes` na raiz do projeto. Para incluir o modelo demo antigo que fica em `artifacts/demo-nb.joblib`, inicie com `-- --models-dir "artifacts"` e escolha `demo-nb.joblib`. Se a lista estiver vazia, salve um modelo na pasta escolhida ou ajuste a pasta ao iniciar o aplicativo. Após criar um artefato, recarregue a página para atualizar a lista.

## Por que usamos `.joblib`?

O **scikit-learn** implementa e ajusta os modelos clássicos. **Joblib** é uma biblioteca Python independente que grava objetos em disco com `joblib.dump` e os recupera com `joblib.load`. Em um artefato como `nb.joblib`, o projeto guarda o pipeline com o TF-IDF ajustado e o classificador, além do limiar de decisão. Assim, uma nova mensagem passa pela mesma transformação usada durante o treino. O arquivo `nb.joblib.json` guarda o resumo do treinamento. Use artefatos de origem confiável e versões compatíveis das bibliotecas, pois a desserialização pode executar código. [Documentação de persistência do scikit-learn](https://scikit-learn.org/stable/model_persistence.html).

TensorFlow e PyTorch são frameworks para construir e treinar modelos. Para NB, regressão logística e SVM, o scikit-learn já fornece os algoritmos de treino e a transformação do texto. O **BERTimbau** usa **PyTorch com Hugging Face Transformers** e salva os pesos, a configuração e o tokenizador em um diretório próprio. [Documentação de modelos do Transformers](https://huggingface.co/docs/transformers/main/en/main_classes/model#transformers.PreTrainedModel.save_pretrained).

## Modelos suportados e limites

`predict` e Streamlit carregam artefatos joblib produzidos por `train`, incluindo variantes técnicas/híbridas. Para estes últimos, releia as limitações do guia 07 e forneça entradas com os campos de que o modelo depende.

**Eles não carregam diretamente o diretório BERTimbau nem arquivos GGUF.** BERT dispõe de `evaluate-bert` e da função Python `predict_bert_frame`; Qwen é acessado por `evaluate-llm`. Usar essas interfaces em mensagens novas exigiria código próprio além dos comandos atuais.

Uma classificação isolada é uma saída experimental, não comprovação de fraude ou de segurança. A entrada pode conter dados privados; não publique mensagens, capturas ou relatórios sem a revisão apropriada.

**Sucesso:** JSON no terminal ou classe/probabilidade na interface, usando o artefato escolhido. Se um modelo não aparecer no seletor, confira se o `.joblib` está dentro da pasta de busca e recarregue a página.

Implementação: [inferência](../src/tcc_phishing/inference.py.md), [parser](../src/tcc_phishing/email_parser.py.md), [Streamlit](../streamlit_app.py.md), [CLI](../src/tcc_phishing/cli.py.md).
