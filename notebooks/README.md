# Execução no Google Colab

Este roteiro é **provisório**: o código do BERTimbau existe, mas ainda não foi
treinado no corpus real. O corpus processado contém textos de e-mails privados.
Antes de enviá-lo ao Colab ou ao Drive, confirme autorização, proteção dos
arquivos e condições de uso. Não publique o corpus no Git.

Se esse processamento for autorizado, selecione um ambiente com GPU em
**Ambiente de execução > Alterar tipo de ambiente de execução**. Substitua
`URL_DO_REPOSITORIO` pela URL real de um repositório acessível ou transfira o
código por um método aprovado. O comando abaixo não funciona com o marcador
literal:

```python
!git clone URL_DO_REPOSITORIO tcc-phishing
%cd tcc-phishing
!pip install -q -e ".[bert]"
```

Monte o Drive apenas se os dados estiverem armazenados nele com autorização.
Não coloque credenciais diretamente no notebook.

```python
from google.colab import drive
drive.mount("/content/drive")
```

Copie o corpus processado para `data/processed/corpus.csv` **somente após a
decisão de privacidade** e execute:

```python
!tcc-phishing train-bert \
  --data data/processed/corpus.csv \
  --output artifacts/bertimbau \
  --epochs 3 --batch-size 8 --gradient-accumulation 2

!tcc-phishing evaluate-bert \
  --data data/processed/corpus.csv \
  --model artifacts/bertimbau \
  --output reports/generated/bertimbau
```

O notebook [colab_setup.ipynb](colab_setup.ipynb) contém essas células prontas.
Ele não baixa dados privados automaticamente. Modelos generativos como Qwen foram transferidos
para trabalhos futuros e não fazem parte do protocolo principal.
