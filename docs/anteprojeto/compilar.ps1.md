# anteprojeto/compilar.ps1

Compila o anteprojeto LaTeX com bibliografia no Windows.

[Código/arquivo original](../../anteprojeto/compilar.ps1) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Define ErrorActionPreference=Stop, muda para a pasta do próprio script e chama pdflatex, bibtex e pdflatex mais duas vezes. Informa ao final o caminho de pre_projeto.pdf.

## Entradas e saídas

Sem parâmetros. Entradas: pre_projeto.tex, bibliografia.bib, capa.sty e imagens referenciadas. Saídas: pre_projeto.pdf e arquivos auxiliares/logs LaTeX dentro de anteprojeto.

## Dependências e integração

PowerShell, distribuição LaTeX compatível com --enable-installer e executáveis pdflatex/bibtex no PATH. Não depende da biblioteca Python de logging; preserva logs nativos da compilação.

## Estrutura

Este arquivo não define uma API de funções Python. Seus campos, células ou etapas são descritos no workflow e nas entradas/saídas acima.

## Falhas, limites e reexecução

Reexecução sobrescreve PDF/auxiliares. Erros de comandos PowerShell terminam, mas o script não verifica explicitamente LASTEXITCODE após cada executável nativo: confira o log/retorno antes de considerar a compilação bem-sucedida. Não foi executado nesta entrega.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
.\anteprojeto\compilar.ps1
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
