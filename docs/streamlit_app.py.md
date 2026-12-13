# streamlit_app.py

Oferece demonstração local de classificação por texto ou upload EML.

[Código/arquivo original](../streamlit_app.py) · [Todos os módulos](AllModules.md) · [Convenções](CONVENCOES.md)

## Papel e workflow

Configura a página e o logging, busca modelos na pasta informada e mostra os caminhos relativos em ordem alfabética na barra lateral. Converte EML em `ParsedEmail` ou encapsula o texto. Ao clicar em **Analisar**, prepara a entrada, carrega o modelo escolhido e exibe a classe e a probabilidade. A busca é repetida a cada execução da interface.

## Entradas e saídas

A opção `--models-dir` indica a pasta de busca recursiva. O padrão é `artifacts/execucoes` na raiz do projeto. Caminhos fornecidos na linha de comando são interpretados a partir do diretório de trabalho. O seletor **Modelo** começa vazio. A análise fica disponível após selecionar um artefato `.joblib` e fornecer texto ou um arquivo EML. A interface exibe o resultado com `st.metric`.

## Dependências e integração

Usa o extra `app` (Streamlit), pandas e os módulos de leitura, preparação, modelos e logging. O artefato deve ser gerado antes com `train`.

Dependências internas detalhadas:

- [src/tcc_phishing/email_parser.py](src/tcc_phishing/email_parser.py.md)
- [src/tcc_phishing/inference.py](src/tcc_phishing/inference.py.md)
- [src/tcc_phishing/logging_utils.py](src/tcc_phishing/logging_utils.py.md)
- [src/tcc_phishing/models.py](src/tcc_phishing/models.py.md)

## Funções e classes

| Função | Responsabilidade |
|---|---|
| `_discover_models(models_dir)` | Mapeia os caminhos relativos dos arquivos `.joblib` aos caminhos em disco, sem abrir os artefatos. |
| `_analyze_message(parsed, model_path, model_label)` | Prepara a mensagem, carrega o artefato selecionado, executa a predição e apresenta resultado ou erro. |
| `main()` | Lê os argumentos, configura o Streamlit e coordena o seletor e as entradas. |

## Falhas, limites e reexecução

A interface mostra uma orientação quando a lista está vazia. Na análise, um modelo removido gera aviso no log e um erro na página. Uma falha ao carregar ou usar o modelo gera erro no log com o tipo da exceção e uma mensagem na página. O log não inclui o conteúdo da mensagem. Use apenas artefatos de origem confiável. [Guia de predição e formatos](execução/05-predicao-e-streamlit.md).

## Como executar

Execute a partir da raiz do projeto, em ambiente com o extra `app` instalado.

```powershell
streamlit run streamlit_app.py -- --models-dir "artifacts/execucoes"
```

Consulte o [TODO](../TODO.txt) para o estado da execução científica e próximos passos.
