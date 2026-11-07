# Refatoração técnica — 07/11/2026

[Mapa dos módulos](AllModules.md) · [Convenções](CONVENCOES.md) · [TODO](../TODO.txt)

Os sete grupos técnicos foram revisados mantendo os caminhos públicos, comandos existentes, colunas e formatos dos artefatos. A execução dos experimentos científicos e as decisões metodológicas continuam separadas no TODO.

## Como navegar no código

- Parsing e anonimização: funções explicitam as etapas MIME, normalização e mascaramento; fallbacks têm diagnóstico sem conteúdo privado.
- Preparação: `prepare_corpus` coordena leitura, filtros, seleção principal, campanhas, splits e gravação. Os helpers preservam a ordem das fontes e dos sorteios.
- Modelos: `_word_vectorizer` cria um estimador novo a cada chamada. Calibração e fusão fora da amostra mantêm seus procedimentos. Os nomes públicos de treino, carregamento e predição continuam disponíveis.
- BERT: tokenização, argumentos e criação do Trainer ficam em auxiliares próprios, com imports opcionais sob demanda. O treino mantém seu comprimento configurável; a inferência mantém 512 tokens.
- Avaliação: extração de vetores e persistência são compartilhadas, enquanto as diferenças de relatórios clássicos/BERT/LLM permanecem nos chamadores.
- Interface: `inference.prepare_prediction_row` compartilha texto e sinais entre CLI e Streamlit. A CLI conserva metadados interativos; a interface conserva suas colunas anteriores.
- Scripts: execução com logging centralizada, critérios de ordenação nomeados, apresentação dividida por slide e etapas de composição/compilação separadas.

As páginas individuais mostram as assinaturas, responsabilidades, dependências e comandos atuais. A preferência por blocos explícitos está nas convenções e é verificada por AST: condicionais inline, lambdas, comprehensions, geradores compactados e instruções com ponto e vírgula não fazem parte do código executável próprio.

## Interfaces adicionais

`prepare_prediction_row(parsed, *, include_metadata=True)` retorna o DataFrame de inferência e os sinais técnicos. `_prediction_row` da CLI continua delegando a esse contrato.

`run_logged_script(operation, logger)` mantém as exceções e os códigos de saída dos scripts. `warn_before_overwrite(path, logger)` apenas emite WARNING: não exige confirmação nem adiciona bloqueio.

Os dois geradores acadêmicos aceitam `--source-dir`, `--output-dir` e `--font-dir`, sem mudar os defaults anteriores. O diretório de fontes fornece `arial.ttf` e `arialbd.ttf` para medição pelo Pillow. XeLaTeX continua exigindo Arial disponível no ambiente. Use pastas de saída alternativas para ensaios.

Os extras `presentation` e `data` declaram Pillow e Jinja2/openpyxl. As ferramentas de desenvolvimento estão no extra `dev`.

## Verificações reproduzíveis

```powershell
python -m pip install -e ".[app,dev,data,presentation]"
python -m pytest
python -m mypy
```

O mypy verifica o código próprio, os testes, scripts e Streamlit. Dependências opcionais sem stubs completos têm exceções específicas; detalhes da álgebra de dtypes do NumPy são uma fronteira dinâmica. pandas permanece verificado. As anotações públicas de arrays e os tipos concretos das etapas conhecidas continuam no código.

Os testes de convenções complementam a inferência do mypy verificando declarações explícitas em argumentos, retornos, globais, locais, atributos e bindings de loops/contextos/exceções. O notebook é inspecionado sem executar instalações ou treinamento.

## Evidências e limites

A comparação com o código anterior à refatoração usou 36 mensagens sintéticas: corpus, campanhas e splits coincidiram exatamente; métricas e predições de NB, regressão logística, SVM, técnico e híbrido foram comparadas com tolerância `1e-12`. A semente NumPy foi fixada somente no harness comparativo para controlar a variabilidade dos dois processos.

As descrições e coordenadas dos 12 slides e todas as partes internas do PPTX temporário coincidiram. Os três artefatos demo existentes foram carregados pelo código refatorado. Os 22 arquivos protegidos de dados, modelos e apresentação mantiveram seus hashes.

Uma diferença na acumulação de floats foi detectada e corrigida preservando `sum` com listas explícitas. Isso mantém a soma compensada do Python atual sem recuperar geradores compactados.

BERT/LLM, coleta e subprocessos foram testados por contratos simulados. Não foram baixados checkpoints, realizadas coletas de rede, executados experimentos científicos nem regenerados materiais acadêmicos oficiais. O runtime local é Python 3.14; a sintaxe é verificada para Python 3.10, sem substituir uma matriz de execução em versões adicionais.
