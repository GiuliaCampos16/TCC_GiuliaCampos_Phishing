# 01 — Preparar o ambiente

[Índice](README.md) · Anterior: [Visão geral](README.md) · Próximo: [02 — Dados atuais](02-dados-atuais.md)

**Objetivo:** executar os comandos com o Python correto e instalar somente o necessário para a primeira rodada na CPU. Você precisa do código completo, acesso ao corpus local ou à demonstração e Python 3.10 ou superior. O código foi verificado localmente com Python 3.14; isso não garante compatibilidade de toda dependência opcional com qualquer versão.

## 1. Abrir o terminal na raiz

No IDE, abra o terminal na pasta do projeto e confira:

```powershell
Get-Location
Test-Path pyproject.toml
Test-Path src/tcc_phishing
```

Os dois últimos resultados devem ser `True`. Se estiver em outra pasta, adapte o exemplo abaixo antes de executá-lo:

```powershell
Set-Location 'C:\caminho\para\TCC'
```

`C:\caminho\para\TCC` é um marcador, não um caminho existente. Você não deve entrar em `docs/execução/` para rodar o pipeline.

## 2. Identificar o Python e criar o ambiente

Confira quais comandos estão disponíveis:

```powershell
python --version
py --version
```

Se `python` funcionar e mostrar uma versão compatível, use:

```powershell
python -m venv .venv
```

Se apenas o launcher `py` funcionar, use esta alternativa **no lugar** da anterior:

```powershell
py -3 -m venv .venv
```

Se `python` abrir a Microsoft Store e `py` não existir, localize a instalação real. Neste computador, o caminho conferido foi:

```powershell
& 'C:\Users\giuli\AppData\Local\Python\bin\python.exe' -m venv .venv
```

Esse último caminho é específico deste computador. Em outro, use o caminho do seu interpretador. Se `.venv` já existir, primeiro confira seu executável; não é necessário recriá-lo a cada sessão.

## 3. Instalar o projeto

```powershell
$Python = ".\.venv\Scripts\python.exe"
& $Python --version
& $Python -m pip install --upgrade pip
& $Python -m pip install -e ".[app,data]"
```

`-e` instala o código em modo editável. As dependências básicas incluem pandas e scikit-learn; `app` acrescenta Streamlit; `data` acrescenta openpyxl e Jinja2 para planilhas e tabelas LaTeX. Não é preciso ativar o ambiente: `& $Python` chama diretamente o executável correto, evitando problemas de política do `Activate.ps1`.

| Extra | Quando usar |
|---|---|
| `app` | Interface Streamlit |
| `data` | Planilha XLSX da RNP e tabela LaTeX de resultados |
| `dev` | Testes, mypy e stubs; opcional para obter classificações |
| `bert` | Treino/inferência BERTimbau; instalação separada no guia 06 |
| `llm`, `llm-cuda`, `llm-cpu` | Backends exploratórios Qwen; guia 07 |
| `presentation` | Materiais acadêmicos com Pillow; não é necessário para resultados dos modelos |

Não instale todos os backends profundos para começar. Eles exigem recursos e compatibilidade adicionais e não aceleram o treino dos classificadores clássicos deste projeto.

## 4. Verificar a instalação

```powershell
& $Python -m pip show tcc-phishing
& $Python -m tcc_phishing --help
& $Python -m tcc_phishing train --help
& $Python -m tcc_phishing evaluate --help
```

A ajuda deve listar `prepare`, `train`, `evaluate`, `compare`, `predict`, `train-bert`, `evaluate-bert`, `evaluate-llm` e `review-sample`. A ajuda funcionar não significa que dados ou modelos já existam.

Se quiser verificar também o código:

```powershell
& $Python -m pip install -e ".[dev]"
& $Python -m pytest
& $Python -m mypy
```

A suíte inclui testes simulados de BERT/LLM: aprovação não significa treino real desses modelos. O teste acadêmico é opcional quando Pillow/Arial não estiverem disponíveis.

## 5. Preparar os próximos capítulos

Copie o [bloco de contexto do índice](README.md#como-manter-os-capítulos-na-mesma-execução). A configuração de UTF-8 nele evita perda de acentos ao enviar os exemplos Python por pipeline no PowerShell. Em cada terminal novo, redefina as variáveis antes de continuar.

**Saída esperada:** `.venv` existente, pacote instalado e ajuda da CLI funcionando. Nenhum modelo é produzido nesta etapa. Reinstalar em modo editável atualiza a instalação/dependências; criar ou alterar o ambiente não reconstrói o corpus.

Se aparecer `No module named tcc_phishing`, volte à raiz e repita a instalação com **o mesmo** `$Python`. Se o erro for do pip, confira a mensagem e as versões; não interprete falha de instalação como erro dos dados. Mais casos estão no [guia 10](10-logs-e-problemas.md).

Implementação: [pyproject.toml](../pyproject.toml.md), [CLI](../src/tcc_phishing/cli.py.md).
