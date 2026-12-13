# Detecção de phishing em e-mails em português

Projeto experimental de TCC que compara **Naive Bayes, regressão logística, SVM linear e BERTimbau** na identificação de phishing. O projeto prepara mensagens rotuladas, treina os classificadores e compara seus resultados em um conjunto de teste. A interface local permite usar um modelo clássico salvo para classificar um texto ou arquivo `.eml`.

As variantes técnica e híbrida e a avaliação com Qwen são experimentos exploratórios. O protocolo, as evidências locais e as pendências do TCC estão registrados no [guia de estudo](GUIA_DE_ESTUDO.md) e no [TODO](TODO.txt).

## Como executar

**Comece pelo [índice dos guias de execução](docs/execução/README.md).** O projeto requer Python 3.10 ou superior. Os comandos dos guias usam PowerShell a partir da raiz do repositório e indicam quais dependências instalar para cada etapa.

| O que você quer fazer | Onde começar |
|---|---|
| Criar o ambiente virtual e verificar a instalação | [01 — Ambiente](docs/execução/01-ambiente.md) |
| Conferir o corpus disponível e registrar sua versão | [02 — Dados atuais](docs/execução/02-dados-atuais.md) |
| Treinar os modelos clássicos e comparar os resultados | [03 — Modelos clássicos](docs/execução/03-modelos-classicos.md) · [04 — Resultados](docs/execução/04-resultados-e-comparacoes.md) |
| Classificar uma mensagem pelo terminal ou pelo Streamlit | [05 — Predição e Streamlit](docs/execução/05-predicao-e-streamlit.md) |
| Executar BERTimbau ou testar os modelos exploratórios | [06 — BERTimbau](docs/execução/06-bertimbau.md) · [07 — Modelos exploratórios](docs/execução/07-modelos-exploratorios.md) |
| Montar um corpus a partir das fontes | [08 — Recriar e baixar dados](docs/execução/08-recriar-e-baixar-dados.md) |
| Fazer uma primeira execução sem acesso a mensagens privadas | [09 — Demonstração sintética](docs/execução/09-demonstracao-sintetica.md) |
| Encontrar logs e diagnosticar falhas | [10 — Logs e problemas](docs/execução/10-logs-e-problemas.md) |

Em um clone novo, a demonstração sintética gera as mensagens, o corpus, o modelo e os relatórios de exemplo. Para usar o corpus real, disponibilize a versão autorizada em `data/processed/corpus.csv`. Os CSVs processados, modelos e relatórios gerados ficam fora do Git e podem conter dados privados. [Organização dos dados](data/README.md).

## Arquitetura

```mermaid
flowchart LR
    A[Mensagens rotuladas] --> B[Preparação e anonimização]
    C[Configuração YAML] --> B
    B --> D[Corpus com treino, validação e teste]
    D --> E[Treinamento]
    E --> F[Modelo salvo]
    D --> G[Avaliação]
    F --> G
    G --> H[Métricas, predições e erros]
    F --> I[Predição pela CLI ou pelo Streamlit]
    J[Texto ou arquivo EML] --> I
```

1. **Preparação.** O comando `prepare` reúne as mensagens das fontes configuradas, mascara identificadores, filtra o texto por idioma e comprimento e remove duplicatas exatas na mesma classe. O corpus principal combina transcrições de phishing do Catálogo de Fraudes da RNP e mensagens legítimas revisadas. Campanhas de mensagens semelhantes são mantidas juntas na divisão dos conjuntos.
2. **Treinamento.** Os modelos clássicos transformam texto em números com TF-IDF e salvam o pipeline ajustado em `.joblib`. O BERTimbau ajusta um modelo de linguagem já treinado e salva pesos e tokenizador em um diretório. Os clássicos atualmente ajustam o modelo em `train` e `validation`. O BERTimbau ajusta em `train` e usa `validation` para escolher o checkpoint.
3. **Avaliação.** A execução padrão aplica o modelo ao conjunto `test` e compara cada previsão com o rótulo de referência. Os relatórios registram precisão, recall, F1 e outras métricas, além de predições e erros individuais.
4. **Predição.** A CLI e o Streamlit preparam o texto ou o `.eml` e usam um modelo `.joblib` existente para retornar a classe e a probabilidade estimada de phishing. O seletor do Streamlit procura modelos nas subpastas de `artifacts/execucoes` por padrão.

## Estrutura do projeto

| Caminho | Responsabilidade |
|---|---|
| `src/tcc_phishing/` | CLI, leitura e anonimização de e-mails, preparação do corpus, modelos, avaliação e logging. |
| `streamlit_app.py` | Interface local para escolher um modelo e classificar mensagens. |
| `configs/` | Configurações YAML das fontes e da divisão do corpus principal e da demonstração. |
| `scripts/` | Coleta, importação, criação de dados sintéticos e geração de tabelas. |
| `tests/` | Testes automatizados do processamento, dos modelos e das interfaces. |
| `notebooks/` | Roteiro para executar BERTimbau no Colab. |
| `docs/` | Guias de execução e documentação técnica por módulo. |
| `data/`, `artifacts/`, `reports/generated/`, `logs/` | Entradas e saídas locais do fluxo, incluindo corpus, modelos, relatórios e logs. |

Para navegar pelo código, consulte o [mapa de módulos e scripts](docs/AllModules.md) e as [convenções de desenvolvimento](docs/CONVENCOES.md).

## Bibliotecas

| Biblioteca | Uso no projeto |
|---|---|
| **scikit-learn** | TF-IDF, classificadores clássicos, calibração da SVM e métricas de avaliação. |
| **pandas**, **NumPy** e **SciPy** | Leitura e manipulação do corpus, cálculos numéricos, bootstrap e teste de McNemar. |
| **PyYAML** e **langdetect** | Leitura das configurações e filtro de idioma. |
| **Joblib** | Gravação e carregamento dos pipelines treinados. |
| **Streamlit** | Interface local, incluída no extra `app`. |
| **PyTorch** e **Transformers** | Treinamento do BERTimbau e avaliação opcional com Qwen. O Qwen em GGUF pode usar **llama-cpp-python**. |
| **openpyxl** e **Jinja2** | Planilhas de auditoria e tabelas LaTeX, incluídas no extra `data`. |
| **pytest** e **mypy** | Testes e verificação de tipos, incluídos no extra `dev`. |

As versões mínimas e os extras estão declarados no [pyproject.toml](pyproject.toml).
