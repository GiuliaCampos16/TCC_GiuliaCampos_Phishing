# 10 — Logs, falhas e retomada

[Índice](README.md) · Anterior: [09 — Demo](09-demonstracao-sintetica.md) · Próximo: [Voltar ao índice](README.md)

**Objetivo:** descobrir em qual etapa uma execução parou e continuar com os arquivos corretos. Pré-requisitos: estar na raiz e conhecer o identificador/corpus usados. As entradas são logs, mensagem do terminal e caminhos; este capítulo não reconstrói dados nem altera modelos automaticamente.

## Onde acompanhar

O logging do projeto escreve em `stderr` e acrescenta registros em `logs/tcc_phishing.log`, em UTF-8, com nível, módulo, arquivo e linha. O formato é semelhante a:

```text
INFO | tcc_phishing.models | models.py:linha | Modelo salvo em um caminho informado.
```

Esse é um formato ilustrativo, não uma linha capturada nem uma numeração fixa. Bibliotecas opcionais podem mostrar suas próprias barras e mensagens. Use os arquivos de métricas produzidos pelo programa como registro do resultado, em vez de tentar extrair todo treinamento a partir do terminal.

O caminho é relativo ao diretório de trabalho, não à instalação do Python. Na raiz do projeto ele corresponde a `TCC/logs/tcc_phishing.log`. A pasta é criada ao configurar o logging em uma execução normal da CLI ou do Streamlit; somente importar módulos ou pedir `--help` não a cria. A suíte de testes usa logs em diretórios temporários isolados, portanto executar `pytest` não garante a existência dessa pasta na raiz.

```powershell
Get-Content logs/tcc_phishing.log -Encoding UTF8 -Tail 50
```

Em um **segundo terminal**, é possível acompanhar novas linhas:

```powershell
Get-Content logs/tcc_phishing.log -Encoding UTF8 -Tail 20 -Wait
```

`-Wait` fica aguardando até `Ctrl+C`; não é travamento. O arquivo compartilhado acumula rodadas e não tem timestamps/IDs de execução. Relacione mensagens pelos caminhos e mantenha seu diário. Não exclua o log durante uma execução nem presuma que as primeiras linhas pertençam à rodada atual.

## Pedir mais diagnóstico na CLI

```powershell
$Python = ".\.venv\Scripts\python.exe"
$Execucao = "execucao-01"
$Corpus = "data/processed/corpus.csv"
$Modelos = "artifacts/execucoes/$Execucao/principal"
$Resultados = "reports/generated/execucoes/$Execucao/principal"

& $Python -m tcc_phishing --verbose predict --model "$Modelos/nb.joblib" --text "Mensagem artificial para conferir a execução"
```

`--verbose` é global e vem **antes** do subcomando. Ele habilita DEBUG; em falhas da CLI, o arquivo recebe tipo/contexto e localização dos frames, sem o texto privado da exceção. A mensagem original continua no console. Os scripts auxiliares usam logging, mas não declaram `--verbose` como opção própria; não acrescente flags que seu `--help` não oferece.

| Nível | Interpretação |
|---|---|
| `INFO` | Etapa, quantidade ou artefato produzido |
| `DEBUG` | Diagnóstico adicional, como parâmetros e fallback |
| `WARNING` | Condição recuperável, meta não atingida ou saída a substituir |
| `ERROR` | Operação que falhou; ler o erro do terminal e a etapa indicada |

Uma sequência de INFO não garante conclusão se a operação foi interrompida antes da gravação. Na CLI principal, erro operacional usa saída 1, erro de argumentos normalmente 2 e interrupção tratada 130. Os scripts preservam seus próprios códigos/exceções. Veja `$LASTEXITCODE` imediatamente após um comando nativo, antes de executar outro que o substitua.

## Problemas frequentes

| Sintoma | Conferir e agir |
|---|---|
| Python abre a Microsoft Store | Usar o executável real para criar `.venv` e depois `& $Python`; guia 01 |
| `No module named tcc_phishing` | Instalar `-e` na raiz com o mesmo interpretador que executa a CLI |
| `Activate.ps1` bloqueado | Os guias usam o executável direto e não exigem alterar a política do sistema |
| Arquivo/modelo não encontrado | Conferir raiz, `$Execucao`, `$Corpus` e o caminho com `Test-Path`; modelo ainda não existe antes do treino |
| Falta `openpyxl` ou Jinja2 | Instalar o extra `data` no mesmo ambiente; guia 01 |
| Falta Streamlit | Instalar `app` e usar `& $Python -m streamlit run streamlit_app.py` |
| Falta Torch/Transformers/datasets | Instalar `bert` ou `llm` conforme a operação; não é necessário para NB/logreg/SVM |
| CUDA é `False` | Conferir hardware, driver e distribuição PyTorch; guia 06 e instalação oficial vinculada ali |
| Qwen recusa CPU | Backend Transformers exige GPU neste projeto; usar GGUF/CPU conforme guia 07 |
| Erro de compilação llama-cpp-python | Conferir compilador/instalação específica do backend; não é erro do corpus |
| Falta de memória | Registrar contexto; em BERT testar lote menor em outra rodada, anotando a mudança; em Qwen conferir backend/quantização/recursos |
| Fonte ausente, ignorando | Conferir YAML e destino de download; fontes principais ainda precisam fornecer ambas as classes |
| Classe phishing com 297, meta 300 | Aviso esperado no corpus atual; resolver auditoria/meta para ciência, sem inventar linhas ou ocultar a meta |
| Split `external` vazio | Os arquivos em disco ainda não compõem esse CSV; conferir/preparar outro corpus no guia 08 |
| Imputador avisa sobre colunas técnicas vazias | Os 20 sinais não foram observados no corpus textual; limitação do guia 07 |
| Tabela não inclui Qwen | Script busca `metrics.json`; LLM usa `*.csv.metrics.json` e resumo próprio |
| `review-sample` retornou 45 e não 100 | Só há 45 candidatos atuais nos splits permitidos |
| Texto com acentos alterados em bloco Python | Usar `$OutputEncoding` UTF-8 antes do here-string, como no índice |
| Arquivo de log não abre | O logger avisa e continua no console; conferir pasta/permissões/espaço |

O projeto registra alguns avisos de sobrescrita, mas eles não pedem confirmação e não impedem a substituição. Notebooks, comandos de cópia, ZIP e exemplos de gravação Python também podem substituir destinos conforme suas próprias regras.

## Pytest e permissões dos diretórios temporários

Se vários casos apresentam `ERROR at setup` e o primeiro traceback termina em `PermissionError: [WinError 5]` no diretório `AppData/Local/Temp/pytest-of-giuli`, a falha ocorre na criação da fixture `tmp_path`, antes de executar o corpo desses testes. A repetição da mesma falha de infraestrutura não demonstra um defeito diferente em cada modelo.

No diagnóstico local de 08/11/2026, essa pasta pertencia à conta `CodexSandboxOffline`, com acesso restrito ao proprietário, ao sistema e aos administradores. A conta `giuli` do PowerShell não constava dessa permissão. O cache `.pytest_cache/v/cache` também tinha permissões restritas. Isso explica a diferença entre a execução no sandbox e a execução pelo usuário. O aviso `PytestCacheWarning`/`WinError 183` no cache é uma segunda ocorrência, distinta do erro de setup.

Na raiz do projeto, execute com um destino novo e sem o cache problemático:

```powershell
$Python = ".\.venv\Scripts\python.exe"
$IdentificadorTeste = [guid]::NewGuid().ToString("N")
$PastaTeste = Join-Path ".cache" "pytest-$IdentificadorTeste"

New-Item -ItemType Directory -Force -Path ".cache" | Out-Null
& $Python -m pytest --basetemp $PastaTeste -p no:cacheprovider --tb=short
```

`--basetemp` direciona as fixtures temporárias para essa pasta específica; `-p no:cacheprovider` desabilita a leitura/gravação de `.pytest_cache`, sem desabilitar testes ou o logging do projeto. Gere outro identificador em cada rodada e em cada contexto de usuário. O pytest pode remover um destino `--basetemp` já existente: use apenas a pasta exclusiva de teste gerada pelo bloco, nunca `.cache` inteira nem um diretório com dados.

O comando foi validado no sandbox com 35 testes aprovados, sem os avisos apresentados. A confirmação no PowerShell do usuário deve ser feita nesse próprio terminal. Não é necessário recriar `.venv` nem alterar permissões globais do AppData para utilizar esse caminho alternativo.

Os caminhos `.venv/Lib/site-packages` no traceback confirmam o pytest do ambiente virtual. O `.venv` ainda utiliza a biblioteca padrão da instalação base em AppData; isso é diferente de usar pacotes de outro ambiente. Os logs destes testes ficam sob `$PastaTeste`, conforme cada teste; o log normal da aplicação continua relativo ao diretório de trabalho.

## Retomar sem perder a rodada

```powershell
Test-Path "$Modelos/nb.joblib"
Test-Path "$Modelos/nb.joblib.json"
Test-Path "$Resultados/test/nb/metrics.json"
Test-Path "$Resultados/test/nb/predictions.csv"
```

Se o treino clássico terminou e apenas a avaliação falhou, mantenha o artefato e repita a avaliação com o mesmo corpus, de preferência em uma pasta nova identificada. Não é preciso treinar novamente só porque um relatório não foi gravado. Se houve mudança de dados/modelo, abra outra rodada.

Em BERT, um diretório parcial ou arquivo de checkpoint isolado não comprova que modelo/tokenizador/manifesto foram concluídos. O projeto não expõe retomada `--resume`; leia o log e preserve o diretório antes de decidir como repetir. Em LLM, linhas com `prediction=-1` representam falhas; um JSON antigo não deve ser associado a um CSV novo sem conferir a rodada.

## O que registrar para pedir ajuda

Informe comando com caminhos ajustados, interpretador/versões, identificador da execução, hash do corpus, etapa que falhou, código de saída e trecho relevante dos logs. Remova conteúdo privado da mensagem original de exceção antes de compartilhar o terminal. Não envie corpos de e-mail, corpus, predições, respostas brutas de LLM, modelos privados ou credenciais como parte de um pedido de debugging.

**Sucesso:** identificar a etapa e os arquivos aproveitáveis antes de repetir. O diagnóstico não promete concluir coletas, resolver recursos externos ou validar cientificamente os resultados.

Implementação: [logging](../src/tcc_phishing/logging_utils.py.md), [CLI](../src/tcc_phishing/cli.py.md), [mapa de módulos](../AllModules.md), [TODO](../../TODO.txt).
