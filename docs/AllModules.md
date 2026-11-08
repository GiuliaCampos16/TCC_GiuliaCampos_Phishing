# AllModules — mapa do projeto

[Resumo da refatoração e verificações](REFATORACAO.md)

[Guias de execução para começar no projeto](execução/README.md): sequência de 11 páginas com instalação, corpus atual, treino/avaliação, leitura dos resultados, predição, modelos opcionais, recriação dos dados e diagnóstico de falhas. Os comandos usam a rodada `execucao-01` e separam resultados principais, exploratórios, externos e de demonstração.

Inventário de código, scripts, testes e configurações em 07/11/2026. Cada arquivo tem uma página própria com workflow, funções, dependências e limites. A documentação descreve o comportamento atual; recursos implementados podem ainda não ter sido executados cientificamente.

[TODO e evidências atuais](../TODO.txt) · [Convenções de código](CONVENCOES.md) · [README](../README.md) · [Guia de estudo](../GUIA_DE_ESTUDO.md) · [Status histórico](../STATUS_DO_PLANO.md)

## Workflow geral

```mermaid
flowchart TD
    R[RNP: coletor e auditoria] --> P[CLI prepare]
    M[MBOX: scan, revisão e finalize] --> P
    Y[Configuração YAML] --> P
    P --> C[Corpus: train, validation e test]
    C --> T[Treino clássico ou BERTimbau]
    T --> A[Artefato do modelo]
    C --> E[Avaliação]
    A --> E
    E --> O[Métricas, predições e erros]
    O --> B[Tabelas e monografia]
    A --> I[CLI predict ou Streamlit]
    X[Fontes externas opcionais] --> P
```

A preparação separa as fontes externas do treinamento. O protocolo principal compara NB, regressão logística, SVM e BERTimbau; módulos técnicos, híbridos e Qwen são exploratórios. Os exemplos de execução devem partir da raiz com instalação editável. Logs operacionais vão para stderr e logs/tcc_phishing.log; JSON permanece no stdout.

## Módulos principais

| Arquivo | Objetivo e documentação |
|---|---|
| `src/tcc_phishing/__init__.py` | [Identifica o pacote e expõe sua versão.](src/tcc_phishing/__init__.py.md) |
| `src/tcc_phishing/__main__.py` | [Permite executar o pacote com python -m tcc_phishing.](src/tcc_phishing/__main__.py.md) |
| `src/tcc_phishing/anonymize.py` | [Mascara identificadores e normaliza textos para comparação.](src/tcc_phishing/anonymize.py.md) |
| `src/tcc_phishing/email_parser.py` | [Converte mensagens MIME/EML/MBOX em ParsedEmail sem navegar ou executar conteúdo.](src/tcc_phishing/email_parser.py.md) |
| `src/tcc_phishing/prepare.py` | [Constrói o corpus anonimizado e divide campanhas inteiras entre os conjuntos.](src/tcc_phishing/prepare.py.md) |
| `src/tcc_phishing/models.py` | [Treina, salva e utiliza classificadores clássicos e variantes exploratórias.](src/tcc_phishing/models.py.md) |
| `src/tcc_phishing/bert_model.py` | [Adapta fine-tuning e inferência do BERTimbau ao corpus do projeto.](src/tcc_phishing/bert_model.py.md) |
| `src/tcc_phishing/evaluation.py` | [Calcula métricas, incerteza, análises de estresse e comparação pareada.](src/tcc_phishing/evaluation.py.md) |
| `src/tcc_phishing/patterns.py` | [Marca indícios descritivos de persuasão e ações solicitadas para revisão.](src/tcc_phishing/patterns.py.md) |
| `src/tcc_phishing/logging_utils.py` | [Centraliza logs legíveis no console e em arquivo com origem de cada registro.](src/tcc_phishing/logging_utils.py.md) |
| `src/tcc_phishing/inference.py` | [Compartilha o preparo de mensagens para CLI e Streamlit.](src/tcc_phishing/inference.py.md) |

## Módulos exploratórios

| Arquivo | Objetivo e documentação |
|---|---|
| `src/tcc_phishing/features.py` | [Extrai sinais técnicos offline de HTML, URLs, cabeçalhos e anexos.](src/tcc_phishing/features.py.md) |
| `src/tcc_phishing/llm_model.py` | [Executa avaliação zero/few-shot opcional com Qwen, fora do protocolo principal.](src/tcc_phishing/llm_model.py.md) |

## Entrypoints e interface

| Arquivo | Objetivo e documentação |
|---|---|
| `src/tcc_phishing/cli.py` | [Organiza todos os comandos públicos do pipeline e suas saídas JSON.](src/tcc_phishing/cli.py.md) |
| `streamlit_app.py` | [Oferece demonstração local de classificação por texto ou upload EML.](streamlit_app.py.md) |

## Scripts

| Arquivo | Objetivo e documentação |
|---|---|
| `scripts/create_demo_data.py` | [Gera 36 mensagens EML sintéticas para validar o encadeamento do software.](scripts/create_demo_data.py.md) |
| `scripts/prepare_legitimate_mailbox.py` | [Importa legítimos privados em duas etapas com revisão explícita antes da finalização.](scripts/prepare_legitimate_mailbox.py.md) |
| `scripts/collect_rnp_catalog.py` | [Coleta transcrições públicas da RNP com deduplicação e trilha de auditoria.](scripts/collect_rnp_catalog.py.md) |
| `scripts/download_public_data.py` | [Baixa arquivos públicos de Phishing Pot e listas em português para auditoria.](scripts/download_public_data.py.md) |
| `scripts/build_rnp_workbook.py` | [Transforma CSVs e metadados da RNP em planilha XLSX de auditoria.](scripts/build_rnp_workbook.py.md) |
| `scripts/build_results_table.py` | [Agrega metrics.json em tabela CSV e LaTeX para os resultados.](scripts/build_results_table.py.md) |
| `scripts/build_presentation.py` | [Gera a apresentação editável OOXML, PDF e visão geral com 12 slides.](scripts/build_presentation.py.md) |
| `scripts/build_speaker_notes.py` | [Cria PDF de ensaio com miniatura e fala de cada slide.](scripts/build_speaker_notes.py.md) |
| `scripts/__init__.py` | [Identifica as ferramentas auxiliares como pacote sem executá-las.](scripts/__init__.py.md) |

## Testes

| Arquivo | Objetivo e documentação |
|---|---|
| `tests/__init__.py` | [Identifica o diretório de testes como pacote Python.](tests/__init__.py.md) |
| `tests/test_logging.py` | [Verifica contrato do logging e separação entre stdout JSON e diagnóstico.](tests/test_logging.py.md) |
| `tests/test_anonymize.py` | [Garante mascaramento dos identificadores comuns e normalização de números variáveis.](tests/test_anonymize.py.md) |
| `tests/test_email_parser.py` | [Confere assunto MIME e extração de texto sem retornar o corpo de script do HTML no exemplo testado.](tests/test_email_parser.py.md) |
| `tests/test_features.py` | [Confere sinais técnicos em mensagem sintética com divergências e HTML suspeito.](tests/test_features.py.md) |
| `tests/test_prepare.py` | [Garante que campanhas não cruzem splits e que CSV respeite mapeamento de assunto/data/ID.](tests/test_prepare.py.md) |
| `tests/test_models.py` | [Confere treino, persistência e inferência de NB, regressão logística e híbrido em dados sintéticos.](tests/test_models.py.md) |
| `tests/test_evaluation.py` | [Confere resumos externos de fontes só phishing e só legítimas.](tests/test_evaluation.py.md) |
| `tests/test_llm.py` | [Valida extração de JSON com prefixo e rejeição de classe desconhecida, sem carregar LLM.](tests/test_llm.py.md) |
| `tests/test_legitimate_mailbox.py` | [Confere remoção de histórico citado e preservação de texto normal no importador.](tests/test_legitimate_mailbox.py.md) |
| `tests/test_code_conventions.py` | [Verifica automaticamente tipagem explícita e fluxo de controle legível.](tests/test_code_conventions.py.md) |
| `tests/test_runtime_contracts.py` | [Testa integrações opcionais com modelos, rede e compilação simulados.](tests/test_runtime_contracts.py.md) |

## Configurações e suporte

| Arquivo | Objetivo e documentação |
|---|---|
| `configs/default.yaml` | [Define fontes e parâmetros do corpus científico principal.](configs/default.yaml.md) |
| `configs/demo.yaml` | [Configura corpus sintético isolado para verificar o software.](configs/demo.yaml.md) |
| `pyproject.toml` | [Declara instalação, dependências, entrypoint e configuração dos testes.](pyproject.toml.md) |
| `notebooks/colab_setup.ipynb` | [Orienta instalação, diagnóstico de GPU e comandos BERT no Colab.](notebooks/colab_setup.ipynb.md) |
| `anteprojeto/compilar.ps1` | [Compila o anteprojeto LaTeX com bibliografia no Windows.](anteprojeto/compilar.ps1.md) |
| `TODO.txt` | [Consolida o estado do projeto e a ordem das próximas etapas.](TODO.txt.md) |
| `.gitignore` | [Mantém dados privados, modelos, logs e intermediários fora do versionamento padrão.](.gitignore.md) |

## Materiais acadêmicos e documentos de apoio

- [Monografia](../monografia/README.md): main.tex coordena capítulos, apêndices e referências; main.pdf é artefato compilado. Resultados definitivos dependem de experimentos auditados.
- [Anteprojeto](../anteprojeto/README.md): texto LaTeX, bibliografia e estilo, imagens, PDFs, apresentação PPTX e roteiros. O [roteiro Markdown](../anteprojeto/ROTEIRO_APRESENTACAO.md) fornece as notas usadas pelos geradores de apresentação/falas.
- [Revisão do orientador](../anteprojeto/REVISAO_COMENTARIOS_THIAGO.md): comentários e decisões sobre o anteprojeto.
- [Dados](../data/README.md): fontes e regras de preparação/privacidade. Conteúdo de raw/private/processed não é transcrito nesta documentação.
- [Colab](../notebooks/README.md): orientação de ambiente e autorização de processamento.
- [Guia de estudo](../GUIA_DE_ESTUDO.md): sequência de conceitos e verificações para compreender o TCC. [STATUS_DO_PLANO](../STATUS_DO_PLANO.md) é histórico de 02/10/2026; diferenças encontradas no disco estão no TODO.

Arquivos gerados (PDF, PPTX, XLSX, imagens, caches e modelos), dados privados e a própria árvore de Markdown de docs não recebem páginas recursivas. Os geradores e os formatos de entrada/saída estão documentados acima.
