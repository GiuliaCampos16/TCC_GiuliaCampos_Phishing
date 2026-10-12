# Monografia

O arquivo principal é `main.tex`. O estilo reproduz provisoriamente o relatório fornecido, mas inclui os elementos ausentes em um TCC. Antes da entrega, confirme com a coordenação:

- nome oficial do curso e da unidade;
- texto exigido na folha de rosto;
- folha de aprovação;
- norma de referências;
- exigência de ficha catalográfica, dedicatória e agradecimentos;
- limites de páginas e regras de depósito.

O nome do orientador já consta em `main.tex` como Tiago Medeiros Carvalho;
confirme apenas a grafia e o vínculo antes da entrega. Compile a partir desta pasta:

```powershell
pdflatex -interaction=nonstopmode -halt-on-error main.tex
bibtex main
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

O Capítulo 6 contém marcadores `--`; eles só devem ser substituídos por resultados gerados pelo pipeline congelado.
