# pyproject.toml

Declara instalação, dependências, entrypoint e configuração dos testes.

[Código/arquivo original](../pyproject.toml) · [Todos os módulos](AllModules.md) · [Convenções](CONVENCOES.md)

## Papel e workflow

Mantém setuptools, layout src, versão e entrypoint. Extras data/presentation declaram Jinja2/openpyxl e Pillow. dev inclui mypy e stubs. tool.mypy verifica código próprio, scripts, testes e Streamlit com assinaturas completas, opcionais e avisos de casts/supressões. Dependências opcionais sem stubs têm exceções específicas; detalhes de dtypes NumPy são uma fronteira dinâmica, sem excluir módulos próprios ou pandas da verificação.

## Entradas e saídas

Entrada: metadados TOML para ferramentas de build/pip/pytest. Saída: pacote instalado, script de console e descoberta de testes. Exige Python >=3.10; versão declarada 0.1.0.

## Dependências e integração

Base e extras científicos permanecem iguais. data: openpyxl e Jinja2. presentation: Pillow. dev: pytest, pytest-cov, mypy, pandas-stubs, types-PyYAML e types-openpyxl. XeLaTeX/BibTeX/pdftoppm/fontes são ferramentas do sistema.

## Estrutura

Este arquivo não define uma API de funções Python. Seus campos, células ou etapas são descritos no workflow e nas entradas/saídas acima.

## Falhas, limites e reexecução

Instalação segue a compatibilidade de Python das dependências. A tipagem não exige instalar backends profundos. NumPy usa follow_imports=skip nas próprias stubs; o código do projeto continua verificado. A validação local usa Python 3.14; a sintaxe é conferida para Python 3.10, sem prometer execução em runtimes não disponíveis.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pip install -e ".[app,dev,data,presentation]"
python -m pytest
python -m mypy
```

Consulte o [TODO](../TODO.txt) para o estado da execução científica e próximos passos.
