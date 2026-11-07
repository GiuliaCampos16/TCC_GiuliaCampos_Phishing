# pyproject.toml

Declara instalação, dependências, entrypoint e configuração dos testes.

[Código/arquivo original](../pyproject.toml) · [Todos os módulos](AllModules.md) · [Convenções](CONVENCOES.md)

## Papel e workflow

pip usa setuptools/wheel para instalar o pacote a partir de src. project.scripts cria tcc-phishing apontando para cli.main. optional-dependencies agrupam app/data/bert/llm/dev; pytest usa tests e saída quiet por padrão.

## Entradas e saídas

Entrada: metadados TOML para ferramentas de build/pip/pytest. Saída: pacote instalado, script de console e descoberta de testes. Exige Python >=3.10; versão declarada 0.1.0.

## Dependências e integração

Dependências base: joblib, langdetect, numpy, pandas, PyYAML, scikit-learn e scipy. Extras: app=streamlit; data=openpyxl; bert=accelerate/datasets/torch/transformers; llm=accelerate/torch/transformers; llm-cuda=bitsandbytes fora do Windows; llm-cpu=llama-cpp-python; dev=pytest/pytest-cov.

## Estrutura

Este arquivo não define uma API de funções Python. Seus campos, células ou etapas são descritos no workflow e nas entradas/saídas acima.

## Falhas, limites e reexecução

Instale extras apenas para a atividade correspondente. Scripts de apresentação também exigem Pillow/ferramentas externas, ainda sem extra dedicado; pandas.to_latex requer Jinja2. Não há configuração de verificador estático nesta etapa. Falhas de build/dependências são reportadas pelo pip.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pip install -e ".[app,dev,data]"
python -m pytest
```

Consulte o [TODO](../TODO.txt) para o estado da execução científica e próximos passos.
