# Dados

Os dados brutos não são versionados. A estrutura esperada é:

```text
data/
  raw/
    phishing_pot/email/*.eml
    ubuntu-br/*.{mbox,txt}
    rnp/rnp.csv
  private/
    legitimos/exportacao.mbox
    legitimos/legitimos_candidatos.csv
    legitimos/legitimos.csv
  processed/
```

## Fontes planejadas

- **RNP:** fonte principal de 300 mensagens de phishing textuais recentes.
- **Legítimos privados:** fonte principal de 300 mensagens recentes, autorizadas,
  anonimizadas e aprovadas manualmente; nunca serão redistribuídas.
- **Phishing Pot:** fonte externa de phishing em português. A licença do
  repositório é CC BY-NC 4.0.
- **Ubuntu-BR:** fonte pública externa de mensagens legítimas; a diferença
  temporal deverá acompanhar qualquer resultado.

As fontes públicas externas podem ser obtidas com o coletor conservador:

```powershell
python scripts/download_public_data.py phishing-pot
python scripts/download_public_data.py ubuntu-br --years 2023 2024 2025
```

O Catálogo da RNP pode ser coletado de forma conservadora pelo script abaixo. O
coletor visita apenas páginas públicas do próprio catálogo, não baixa imagens,
não abre links contidos nas mensagens e mantém uma trilha de auditoria:

```powershell
python scripts/collect_rnp_catalog.py --target 300
python scripts/build_rnp_workbook.py
```

Os arquivos gerados em `data/raw/rnp/` são:

- `rnp.csv`: 300 transcrições textuais sem duplicatas exatas, usadas pelo pipeline;
- `rnp_catalogo_auditoria.csv`: todos os registros inspecionados e os motivos de exclusão;
- `rnp_catalogo_metadata.json`: data, fonte, critério e contagens da coleta;
- `rnp_catalogo_300.xlsx`: planilha formatada para auditoria ou importação no Google Sheets.

O agrupamento de variações da mesma campanha é uma etapa posterior e não deve ser
confundido com a remoção de duplicatas exatas realizada pelo coletor. Registre a
data da coleta e confirme com o orientador as condições de uso e publicação.

O uso em pesquisa não elimina direitos autorais ou de privacidade. Preserve as citações, verifique os termos de cada fonte antes de redistribuir e publique somente identificadores e resultados agregados quando a redistribuição do conteúdo não estiver claramente autorizada.

## E-mails legítimos privados

Coloque o MBOX exportado somente em `data/private/legitimos/`. A pasta é ignorada
pelo Git. Gere a planilha de revisão com:

```powershell
python scripts/prepare_legitimate_mailbox.py scan --input data/private/legitimos/exportacao.mbox
```

Na planilha `legitimos_candidatos.csv`, revise o texto anonimizado, preencha a
categoria e marque `incluir=1` e `revisado_privacidade=1` em exatamente 300
mensagens. Depois gere a base final:

```powershell
python scripts/prepare_legitimate_mailbox.py finalize
```

O arquivo `legitimos.csv` entra no treinamento, mas não deve ser publicado. Não
forneça senhas, não exporte anexos e mantenha registro das autorizações recebidas.
