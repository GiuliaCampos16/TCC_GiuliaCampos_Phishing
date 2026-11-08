# 06 — Treinar e avaliar BERTimbau

[Índice](README.md) · Anterior: [05 — Predição](05-predicao-e-streamlit.md) · Próximo: [07 — Exploratório](07-modelos-exploratorios.md)

**Objetivo:** ajustar o BERTimbau ao corpus e produzir relatórios no mesmo teste dos clássicos. Pré-requisitos: corpus auditado/protocolo definido para o experimento científico, ambiente compatível e recursos computacionais. No estado local conferido, PyTorch/Transformers ainda não estão instalados e não existe checkpoint científico treinado.

O projeto usa `neuralmind/bert-base-portuguese-cased`, publicado pela NeuralMind como [BERTimbau Base](https://huggingface.co/neuralmind/bert-base-portuguese-cased). A primeira chamada pode baixar o checkpoint/tokenizador se ainda não estiverem em cache. Isso não é baixar o corpus nem treinar automaticamente na internet.

## 1. Instalação local e conferência da GPU

Na raiz do projeto:

```powershell
$Python = ".\.venv\Scripts\python.exe"
$Execucao = "execucao-01"
$Corpus = "data/processed/corpus.csv"
$Modelos = "artifacts/execucoes/$Execucao/principal"
$Resultados = "reports/generated/execucoes/$Execucao/principal"
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$env:PYTHONIOENCODING = "utf-8"

& $Python -m pip install -e ".[bert]"
```

O extra instala as bibliotecas, mas não garante que uma GPU esteja acessível. Para a distribuição de PyTorch adequada a Windows/CUDA/CPU e à versão do Python, use o [seletor oficial de instalação](https://pytorch.org/get-started/locally/). Execute a instalação com o mesmo interpretador do projeto, substituindo o prefixo genérico `pip` por `& $Python -m pip`. Não copie uma versão CUDA de outro computador sem conferir sua compatibilidade.

```powershell
@'
import platform
import torch
import transformers

python_version: str = platform.python_version()
cuda_available: bool = torch.cuda.is_available()
print("Python:", python_version)
print("PyTorch:", torch.__version__)
print("Transformers:", transformers.__version__)
print("CUDA disponível:", cuda_available)

if cuda_available:
    gpu_name: str = torch.cuda.get_device_name(0)
    print("GPU:", gpu_name)
'@ | & $Python -
```

`False` indica que o PyTorch desse ambiente não disponibiliza CUDA, não um defeito nos dados. BERT pode executar em CPU no código atual, com custo maior; para o experimento completo, prefira um ambiente GPU adequado. O backend deste projeto seleciona CUDA ou CPU, sem opção específica para outros aceleradores. Não há duração fixa garantida.

Se instalar uma versão diferente de Python for necessário, crie outro ambiente em `venv/bert` e redefina `$Python` para seu `Scripts/python.exe`; não remova o ambiente clássico para tentar resolver uma dependência opcional. O diretório `venv/` já é ignorado pelo Git.

## 2. Fine-tuning local

Somente depois de confirmar ambiente e dados:

```powershell
& $Python -m tcc_phishing train-bert --data $Corpus --output "$Modelos/bertimbau" --base-model neuralmind/bert-base-portuguese-cased --epochs 3 --batch-size 8 --gradient-accumulation 2 --max-length 512 --seed 42
```

| Parâmetro | Efeito |
|---|---|
| `--base-model` | Identificador do checkpoint inicial |
| `--epochs 3` | Limite de épocas; early stopping pode encerrar antes |
| `--batch-size 8` | Tamanho do lote de treino |
| `--gradient-accumulation 2` | Acumula gradientes de dois passos antes de atualizar |
| `--max-length 512` | Truncamento na tokenização de treino |
| `--seed 42` | Semente registrada no treino |
| `--output` | Diretório do modelo, tokenizador e checkpoints |

No corpus atual, o treino recebe **417 mensagens** e a seleção de checkpoint usa **90 de validação**, pelo F1 de phishing. As 90 de teste não participam desse ajuste. A saída inclui pesos/configurações/tokenizador do Transformers e `tcc_model.json`; o nome exato do arquivo de pesos pode variar com a biblioteca. Não procure um `.joblib` para BERT.

Repetir o treino no mesmo diretório pode substituir arquivos e compartilhar checkpoints anteriores. Para outra execução, use outro identificador. O comando não oferece uma opção própria de retomada `--resume`; não presuma que repetir equivale a continuar um treino interrompido.

## 3. Avaliar o checkpoint selecionado

```powershell
& $Python -m tcc_phishing evaluate-bert --data $Corpus --model "$Modelos/bertimbau" --split test --output "$Resultados/test/bertimbau" --batch-size 16 --bootstrap 1000 --seed 42
```

`--model` aponta ao diretório salvo, não ao checkpoint base. A avaliação gera `metrics.json`, `predictions.csv`, `errors.csv` e matriz para splits não externos. O teste atual deve conter 90 linhas. Os relatórios permitem a leitura, tabela e McNemar do guia 04.

**Limite do código atual:** a inferência trunca em 512 tokens, independentemente de um comprimento diferente registrado no treino. Este tutorial mantém 512 nos dois momentos. Não reduza `--max-length` para resolver memória sem registrar a mudança metodológica. Reduzir lote/acumulação também exige registro. Os clássicos usam `train+validation` no ajuste, portanto a diferença de protocolo precisa acompanhar a comparação científica.

Para diagnóstico de validação, `evaluate-bert` também aceita `--split validation`; use uma pasta `principal/validation/bertimbau`. Esse conjunto já selecionou o checkpoint, portanto seu resultado não equivale a teste independente. As visões `balanced_view` e `stress_13_percent` são produzidas pelo avaliador clássico de teste; a avaliação BERT atual não as acrescenta automaticamente.

Para avaliação externa, somente depois de preparar e auditar um corpus com linhas `external` conforme o guia 08, redefina `$Corpus` para ele e confirme a correspondência das fontes principais com o experimento:

```powershell
& $Python -m tcc_phishing evaluate-bert --data $Corpus --model "$Modelos/bertimbau" --split external --output "$Resultados/external/bertimbau" --batch-size 16 --seed 42
```

O relatório externo usa `external_by_source`, sem os intervalos/matriz do teste principal; não existem linhas externas no CSV atual. Mantenha os arquivos dessa análise separados dos de `test/`.

## 4. Alternativa no Colab

O código precisa estar no Colab e o corpus processado contém textos privados. Decida previamente a autorização/proteção desse processamento. Transferir o CSV para Colab/Drive não é uma etapa automática deste projeto.

No **PowerShell do computador**, pode-se preparar um ZIP somente do código necessário:

```powershell
New-Item -ItemType Directory -Force -Path "artifacts/execucoes/$Execucao" | Out-Null
Compress-Archive -Path pyproject.toml,README.md,src -DestinationPath "artifacts/execucoes/$Execucao/codigo-colab.zip"
```

Esse ZIP não inclui `data/`, ambientes virtuais ou relatórios. Se já existir, escolha outro destino; este comando de arquivo não usa a política de sobrescrita da CLI. Envie o ZIP pelo painel de arquivos do Colab e selecione GPU nas configurações do ambiente. Em células Colab, usando os nomes dos exemplos:

```python
!unzip -q /content/codigo-colab.zip -d /content/tcc-phishing
%cd /content/tcc-phishing
!python -m pip install -e ".[bert]"
```

Rode o diagnóstico Python de GPU da seção 1 em outra célula, copiando somente o código entre os delimitadores PowerShell. Após a decisão de privacidade, envie `corpus.csv` separadamente para `/content/corpus.csv`:

```python
!mkdir -p data/processed
!cp /content/corpus.csv data/processed/corpus.csv
!python -m tcc_phishing train-bert --data data/processed/corpus.csv --output artifacts/execucoes/execucao-01/principal/bertimbau --epochs 3 --batch-size 8 --gradient-accumulation 2 --max-length 512 --seed 42
!python -m tcc_phishing evaluate-bert --data data/processed/corpus.csv --model artifacts/execucoes/execucao-01/principal/bertimbau --split test --output reports/generated/execucoes/execucao-01/principal/test/bertimbau --batch-size 16 --bootstrap 1000 --seed 42
```

Esses blocos contêm comandos de notebook/Linux, não são PowerShell. Se o arquivo tiver outro nome ou a execução outro identificador, ajuste os caminhos em ambos os comandos. As versões instaladas, GPU, seed e hash do CSV precisam entrar no diário experimental.

Antes de encerrar o ambiente, exporte artefatos e relatórios:

```python
!zip -qr /content/resultados-bert-execucao-01.zip artifacts/execucoes/execucao-01/principal/bertimbau reports/generated/execucoes/execucao-01/principal/test/bertimbau
```

Baixe esse ZIP pelo painel de arquivos e extraia na raiz do projeto local, preservando a árvore de diretórios. Não publique o ZIP: ele inclui modelo e relatórios com conteúdo privado. Depois, a tabela do guia 04 encontrará BERT em `principal/test/bertimbau`. O [notebook existente](../../notebooks/colab_setup.ipynb) é outro ponto de partida, com caminhos mais simples; adapte-os à organização desta execução antes de rodar.

**Sucesso:** checkpoint local completo e relatórios do teste com o mesmo corpus dos demais modelos. Treino com biblioteca simulada na suíte de testes não substitui esse experimento real. Para falta de memória, instalação ou download, veja o guia 10; preserve logs antes de trocar parâmetros.

Implementação: [BERT](../src/tcc_phishing/bert_model.py.md), [notebook](../notebooks/colab_setup.ipynb.md), [avaliação](../src/tcc_phishing/evaluation.py.md).
