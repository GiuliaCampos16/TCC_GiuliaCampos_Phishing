# 07 — Técnico, híbrido e Qwen

[Índice](README.md) · Anterior: [06 — BERTimbau](06-bertimbau.md) · Próximo: [08 — Dados](08-recriar-e-baixar-dados.md)

**Objetivo:** executar as implementações exploratórias e localizar suas saídas. Elas estão preservadas no código, mas não compõem a comparação principal exigida no TCC atual. Pré-requisitos: ambiente básico e corpus conferido; para Qwen, um backend e recursos adicionais.

## 1. Separar artefatos e relatórios

```powershell
$Python = ".\.venv\Scripts\python.exe"
$Execucao = "execucao-01"
$Corpus = "data/processed/corpus.csv"
$ModelosExploratorios = "artifacts/execucoes/$Execucao/exploratorios"
$ResultadosExploratorios = "reports/generated/execucoes/$Execucao/exploratorios"

New-Item -ItemType Directory -Force -Path $ModelosExploratorios | Out-Null
New-Item -ItemType Directory -Force -Path $ResultadosExploratorios | Out-Null
```

## 2. Técnico e híbrido

`technical` usa sinais como URLs, HTML e autenticação com imputação, padronização e regressão logística. `hybrid` combina um classificador textual e um técnico por probabilidades fora da amostra; seleciona NB/SVM textual na validação antes de ajustar a fusão.

**No corpus atual, as 20 colunas técnicas estão inteiramente sem observações.** Um pipeline conseguir produzir um número não significa que o componente técnico tenha informação útil. O imputador pode avisar sobre colunas vazias. Use os comandos para compreender o encadeamento, sem apresentar esses resultados como comparação adequada de sinais técnicos da RNP/coleção privada.

```powershell
& $Python -m tcc_phishing train --data $Corpus --model technical --output "$ModelosExploratorios/technical.joblib" --seed 42
& $Python -m tcc_phishing train --data $Corpus --model hybrid --output "$ModelosExploratorios/hybrid.joblib" --seed 42

& $Python -m tcc_phishing evaluate --data $Corpus --model "$ModelosExploratorios/technical.joblib" --split test --output "$ResultadosExploratorios/test/technical" --bootstrap 1000 --seed 42
& $Python -m tcc_phishing evaluate --data $Corpus --model "$ModelosExploratorios/hybrid.joblib" --split test --output "$ResultadosExploratorios/test/hybrid" --bootstrap 1000 --seed 42
```

Os arquivos são `.joblib`/metadados e os mesmos relatórios clássicos do guia 04. O híbrido pode incluir `text_probability` e `technical_probability` nas predições. Avalie a adequação das fontes antes de interpretar essas colunas.

Para aprender com sinais presentes, use a base artificial do guia 09, cujo EML inclui metadados sintéticos. Faça isso em outra rodada: altere `$Execucao` e `$Corpus` **antes** de definir os caminhos deste capítulo. Não misture métricas sintéticas com as do corpus real. Reexecutar com os mesmos destinos substitui os arquivos.

## 3. Qwen: escolher um dos backends

O comando `evaluate-llm` faz inferência zero/few-shot; ele não implementa fine-tuning da LLM. O padrão é `Qwen/Qwen3-4B-Instruct-2507`. Seu [model card oficial](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) documenta a necessidade de Transformers compatível com Qwen3; versões anteriores a 4.51 não reconhecem essa arquitetura. O extra do projeto já declara esse mínimo, mas a compatibilidade do ambiente completo deve ser conferida.

| Backend no projeto | Requisito e origem dos pesos |
|---|---|
| Transformers | **Exige CUDA acessível** no código atual; baixa checkpoint/tokenizador pelo identificador se não estiverem em cache |
| llama-cpp-python | Usa **CPU** (`n_gpu_layers=0`); exige arquivo GGUF local compatível fornecido por você |

Não use a rota Transformers em CPU esperando apenas maior demora: este projeto a recusa explicitamente. O arquivo GGUF não é um `.joblib`, nem os pesos normais do repositório Transformers. O código não escolhe nem baixa uma conversão GGUF automaticamente.

### Rota GPU com Transformers

```powershell
& $Python -m pip install -e ".[llm]"
```

Faça o diagnóstico `torch.cuda.is_available()` do guia 06 e confira a instalação de PyTorch. Em ambiente compatível, o extra `llm-cuda` declara bitsandbytes **somente fora do Windows**:

```powershell
& $Python -m pip install -e ".[llm,llm-cuda]"
```

O código tenta configuração de quatro bits e pode usar float16 quando essa configuração falha. Isso não garante que o carregamento caiba na GPU; falhas posteriores podem interromper a execução. No Windows, esse extra não instala bitsandbytes por causa do marcador do próprio projeto. Registre backend/quantização/versões no diário em vez de presumir que todo ambiente usa quatro bits.

Comece com um **teste exploratório de cinco mensagens**:

```powershell
& $Python -m tcc_phishing evaluate-llm --data $Corpus --base-model Qwen/Qwen3-4B-Instruct-2507 --split test --limit 5 --seed 42 --output "$ResultadosExploratorios/llm/zero-shot-5.csv"
& $Python -m tcc_phishing evaluate-llm --data $Corpus --base-model Qwen/Qwen3-4B-Instruct-2507 --split test --few-shot --limit 5 --seed 42 --output "$ResultadosExploratorios/llm/few-shot-5.csv"
```

`--few-shot` acrescenta até dois exemplos phishing e um legítimo, selecionados somente de `train`. `--limit 5` amostra até cinco mensagens do split com a semente indicada, não as primeiras cinco. Com o mesmo corpus/split/seed/limite, as duas rotas selecionam as mesmas mensagens; ainda assim confira IDs e falhas antes de comparar.

Para avaliar o teste inteiro de 90 mensagens, **remova `--limit 5`** e use outros nomes, como `zero-shot.csv` e `few-shot.csv`, registrando o protocolo. A primeira chamada pode demorar por download e carga de pesos; as 90 inferências também têm custo. Não extrapole métricas de cinco exemplos como desempenho do corpus.

### Rota CPU com GGUF

```powershell
& $Python -m pip install -e ".[llm-cpu]"
```

Escolha e baixe separadamente um GGUF compatível com o modelo/tokenizador/formato de chat desejado, pela página de arquivos da distribuição escolhida. Confira procedência, licença e versão. Este repositório não fornece um link ou quantização GGUF selecionados para você; não substitua pelo arquivo de um modelo diferente sem registrar a mudança.

A instalação de llama-cpp-python pode exigir compilação nativa; no Windows, a documentação do backend descreve compiladores e alternativas de instalação. Consulte as [instruções oficiais](https://llama-cpp-python.readthedocs.io/en/latest/) se o pip falhar.

Adapte o caminho antes de executar:

```powershell
$Gguf = 'C:\caminho\para\modelo-qwen-compativel.gguf'
Test-Path $Gguf

& $Python -m tcc_phishing evaluate-llm --data $Corpus --gguf $Gguf --split test --limit 5 --seed 42 --output "$ResultadosExploratorios/llm/gguf-zero-shot-5.csv"
& $Python -m tcc_phishing evaluate-llm --data $Corpus --gguf $Gguf --split test --few-shot --limit 5 --seed 42 --output "$ResultadosExploratorios/llm/gguf-few-shot-5.csv"
```

O caminho é um marcador até ser substituído por um arquivo existente. Com `--gguf`, é esse arquivo que determina o modelo efetivo. O backend usa CPU; tempo e memória dependem do arquivo, contexto e máquina. Não há garantia de que uma quantização arbitrária funcione no hardware disponível.

## 4. Ler as saídas LLM

Para `zero-shot-5.csv`, a CLI grava:

```text
exploratorios/llm/zero-shot-5.csv
exploratorios/llm/zero-shot-5.csv.metrics.json
```

O CSV contém `record_id`, `source`, `label`, `prediction`, `probability_phishing`, `acao_solicitada`, `indicios`, `raw_response` e `error`. Uma falha individual recebe `prediction=-1`, probabilidade ausente e descrição do erro; a execução tenta continuar nas demais linhas.

```powershell
Get-Content "$ResultadosExploratorios/llm/zero-shot-5.csv.metrics.json" -Raw -Encoding UTF8
```

Veja `rows`, `valid` e `errors`. As métricas são calculadas **somente nas predições válidas**; uma boa métrica com muitas falhas não significa bom desempenho em todas as mensagens. Se nenhuma for válida, a CLI imprime o resumo e o CSV existe, mas o JSON de métricas adicional não é criado nessa saída antecipada. Não reutilize um JSON antigo de tentativa anterior.

`probability_phishing` vem da confiança declarada pela LLM, invertida quando a classe é legítima; não é uma calibração estatística equivalente à SVM. `raw_response`, indícios e erros podem conter conteúdo privado, embora os logs evitem esses textos.

O agregador do guia 04 procura arquivos chamados **`metrics.json`**, portanto ignora `*.csv.metrics.json`. A CLI LLM também não gera automaticamente a mesma matriz/intervalos bootstrap dos avaliadores clássico/BERT. Leia seu resumo próprio; não renomeie arquivos para forçar uma tabela incompatível. Registrar custo, falhas, backend e quantização é parte desta exploração.

## 5. Outros splits e avaliação externa

O parâmetro `--split` também aceita `validation` e `external`. Na validação, mantenha outro nome de CSV e não ajuste prompts com base no teste. Para fontes externas, primeiro siga o guia 08 e redefina `$Corpus` para uma versão que realmente contenha linhas externas; confira a cobertura e a relação com o protocolo principal.

Exemplo **condicional**, usando o backend GGUF já instalado e `$Gguf` definido na seção 3:

```powershell
& $Python -m tcc_phishing evaluate-llm --data $Corpus --gguf $Gguf --split external --limit 5 --seed 42 --output "$ResultadosExploratorios/external/llm/gguf-zero-shot-5.csv"
```

Para Transformers, retire `--gguf $Gguf` e informe `--base-model Qwen/Qwen3-4B-Instruct-2507` no ambiente GPU; `--few-shot` continua disponível. Sem linhas externas, a operação falha antes de produzir uma avaliação útil. Quando existem predições válidas, o resumo externo apresenta `external_by_source` e, se houver ambas as classes válidas, métricas combinadas exploratórias. Elas não substituem o resultado de cada fonte nem entram na tabela principal. Os relatórios técnico/híbrido também aceitam `evaluate --split external`, usando seus `.joblib` e destinos em `exploratorios/external/<modelo>`.

**Sucesso:** artefatos/relatórios isolados para técnico/híbrido ou CSV LLM com cobertura e falhas interpretáveis. Nenhuma dessas saídas altera o escopo principal do TCC.

Implementação: [modelos](../src/tcc_phishing/models.py.md), [sinais técnicos](../src/tcc_phishing/features.py.md), [LLM](../src/tcc_phishing/llm_model.py.md), [CLI](../src/tcc_phishing/cli.py.md).
