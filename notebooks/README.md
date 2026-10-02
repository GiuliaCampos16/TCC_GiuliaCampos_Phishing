# Execução no Google Colab

Selecione um ambiente com GPU em **Ambiente de execução > Alterar tipo de ambiente de execução**. Em seguida:

```python
!git clone URL_DO_REPOSITORIO tcc-phishing
%cd tcc-phishing
!pip install -q -e ".[bert]"
```

Monte o Drive apenas se os dados estiverem armazenados nele. Não coloque credenciais diretamente no notebook.

```python
from google.colab import drive
drive.mount("/content/drive")
```

Copie o corpus processado e execute:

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
Ele não baixa dados privados. Modelos generativos como Qwen foram transferidos
para trabalhos futuros e não fazem parte do protocolo principal.
