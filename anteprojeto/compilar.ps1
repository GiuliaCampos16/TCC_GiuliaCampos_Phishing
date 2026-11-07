# Compila a partir da pasta do anteprojeto, independentemente do diretório atual.
$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

# A primeira passagem prepara as referências usadas pelo BibTeX.
pdflatex --enable-installer -interaction=nonstopmode -halt-on-error -file-line-error pre_projeto.tex
bibtex pre_projeto

# As duas passagens seguintes resolvem referências e paginação.
pdflatex --enable-installer -interaction=nonstopmode -halt-on-error -file-line-error pre_projeto.tex
pdflatex --enable-installer -interaction=nonstopmode -halt-on-error -file-line-error pre_projeto.tex

Write-Host "Anteprojeto compilado em: $PSScriptRoot\pre_projeto.pdf"
