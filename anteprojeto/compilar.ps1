$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

pdflatex --enable-installer -interaction=nonstopmode -halt-on-error -file-line-error pre_projeto.tex
bibtex pre_projeto
pdflatex --enable-installer -interaction=nonstopmode -halt-on-error -file-line-error pre_projeto.tex
pdflatex --enable-installer -interaction=nonstopmode -halt-on-error -file-line-error pre_projeto.tex

Write-Host "Anteprojeto compilado em: $PSScriptRoot\pre_projeto.pdf"
