# Execução: dos dados atuais aos resultados

Este é o ponto de entrada para executar o projeto pela primeira vez. O objetivo é carregar o corpus já preparado, treinar classificadores e entender o que eles produzem. Você não precisa ler todos os módulos antes de começar.

Os comandos destes guias são instruções para você executar. A criação desta documentação não treinou modelos, não baixou dados e não substituiu artefatos existentes.

## Caminho principal

Siga [01 — Ambiente](01-ambiente.md), [02 — Dados atuais](02-dados-atuais.md), [03 — Modelos clássicos](03-modelos-classicos.md) e [04 — Resultados](04-resultados-e-comparacoes.md). Depois use [05 — Predição e Streamlit](05-predicao-e-streamlit.md) para classificar mensagens.

```mermaid
flowchart LR
    A[Ambiente Python] --> B[Conferir corpus atual]
    B --> C[Treinar NB, logreg e SVM]
    C --> D[Avaliar no teste]
    D --> E[Métricas, erros e comparações]
    C --> F[Classificar texto ou EML]
```

| Quero fazer | Guia |
|---|---|
| Instalar e confirmar que os comandos funcionam | [01 — Ambiente](01-ambiente.md) |
| Entender o que já existe e registrar a versão dos dados | [02 — Dados atuais](02-dados-atuais.md) |
| Treinar e avaliar os três modelos clássicos na CPU | [03 — Modelos clássicos](03-modelos-classicos.md) |
| Ler resultados, comparar erros e gerar tabelas | [04 — Resultados e comparações](04-resultados-e-comparacoes.md) |
| Usar um modelo salvo no terminal ou na interface | [05 — Predição e Streamlit](05-predicao-e-streamlit.md) |
| Executar BERTimbau localmente ou no Colab | [06 — BERTimbau](06-bertimbau.md) |
| Experimentar técnico, híbrido ou Qwen | [07 — Modelos exploratórios](07-modelos-exploratorios.md) |
| Baixar fontes ou reconstruir o corpus | [08 — Recriar e baixar dados](08-recriar-e-baixar-dados.md) |
| Testar com mensagens artificiais | [09 — Demonstração sintética](09-demonstracao-sintetica.md) |
| Entender avisos e resolver falhas | [10 — Logs e problemas](10-logs-e-problemas.md) |

## O que já existe neste computador

Conferência local de **07/11/2026**; esses arquivos privados e gerados não acompanham necessariamente uma cópia obtida pelo Git.

| Item | Situação |
|---|---|
| `data/processed/corpus.csv` | 597 mensagens: 300 legítimas e 297 phishing |
| Splits principais | 417 treino, 90 validação e 90 teste; nenhuma linha externa |
| Fontes principais | 300 transcrições RNP e 300 legítimos finalizados antes dos filtros do corpus |
| Phishing Pot | 620 EMLs locais; não aparecem no corpus atual |
| Ubuntu-BR | Não está disponível localmente |
| Modelos salvos | Apenas `demo-nb`, `demo-technical` e `demo-hybrid` |
| Resultados definitivos | Ainda não produzidos; não há métricas científicas finais para reproduzir |

O código permite executar o corpus atual, mas a meta de 300 phishing após filtros não foi atingida e a auditoria/protocolo ainda têm pendências no [TODO](../../TODO.txt). Trate uma primeira execução como exploração técnica. Antes de usar o teste para conclusões, resolva o protocolo e congele os dados. Resultados já observados no teste não devem orientar decisões posteriores como se o teste permanecesse intocado.

## Como manter os capítulos na mesma execução

Todos os comandos PowerShell partem da **raiz do projeto**, onde estão `pyproject.toml`, `src/` e `configs/`. Os caminhos não são relativos à pasta desta documentação.

Depois de criar o ambiente no guia 01, use este bloco sempre que abrir outro terminal:

```powershell
$Python = ".\.venv\Scripts\python.exe"
$Execucao = "execucao-01"
$Corpus = "data/processed/corpus.csv"
$Modelos = "artifacts/execucoes/$Execucao/principal"
$Resultados = "reports/generated/execucoes/$Execucao/principal"
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$env:PYTHONIOENCODING = "utf-8"
```

`$Python` seleciona o interpretador do projeto; `$Execucao` identifica os arquivos da rodada; `$Corpus` seleciona a base. Mantenha esses valores nos capítulos seguintes. Para retomar uma rodada, use o identificador anterior; para outro experimento, troque por `execucao-02` antes de treinar. Não gere um identificador diferente ao passar do treino para a avaliação.

Os exemplos usam esta organização:

```text
artifacts/execucoes/execucao-01/
  principal/nb.joblib, logreg.joblib, svm.joblib, bertimbau/
  exploratorios/technical.joblib, hybrid.joblib
  demonstracao/nb.joblib
reports/generated/execucoes/execucao-01/
  principal/test/<modelo>/
  principal/external/<modelo>/
  exploratorios/test/<modelo>/
  exploratorios/llm/
  demonstracao/test/nb/
```

Os programas criam várias dessas pastas ao gravar. Reexecutar com os mesmos destinos pode sobrescrever modelos e relatórios: um WARNING informa isso, mas não bloqueia. Dados, modelos, relatórios e logs são ignorados pelo Git; isso não impede sincronização pelo OneDrive.

## O que significa cada saída

**Treinar** ajusta parâmetros e salva um modelo. **Avaliar** aplica esse modelo a mensagens rotuladas e calcula erros/métricas. **Predizer** classifica uma entrada nova; sem rótulo real, isso não calcula desempenho.

O JSON exibido no terminal é o resumo da operação. Os logs mostram andamento e falhas; os artefatos e relatórios são os arquivos gravados nos caminhos informados. Bootstrap representa incerteza de métricas, não novos modelos. A confiança declarada por uma LLM não equivale automaticamente à probabilidade calibrada dos classificadores.

Predições e erros podem carregar textos privados. Nesta documentação, contagens são reais; frases de classificação são artificiais e não há números inventados de desempenho.

[Próximo: 01 — Ambiente](01-ambiente.md) · [Mapa técnico](../AllModules.md) · [Convenções](../CONVENCOES.md)
