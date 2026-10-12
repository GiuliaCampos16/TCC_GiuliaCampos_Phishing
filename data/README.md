# Dados

Os dados brutos não são versionados no Git. A estrutura usada pelo projeto é:

```text
data/
  raw/
    phishing_pot/email/*.eml
    ubuntu-br/*.{mbox,txt}
    rnp/rnp.csv
  private/
    legitimos/legitimos_candidatos.csv
    legitimos/legitimos.csv              # criado somente após revisão
  processed/
    corpus.csv                           # criado pelo comando prepare
```

O MBOX exportado pode permanecer fora do projeto. Neste computador ele está em
`C:\Users\giuli\Downloads\takeout-20261002T161019Z-1-001\Takeout\Mail\TCC_Legítmos.mbox`.
Os CSVs privados ficam dentro do projeto por escolha da pesquisadora. O
`.gitignore` evita commits, mas **não impede sincronização pelo OneDrive**.
O MBOX bruto pode conter anexos; o parser ignora seu conteúdo, mas não os
remove do arquivo exportado.

## Fontes planejadas

- **RNP:** fonte principal de 300 mensagens de phishing textuais recentes.
- **Legítimos privados:** fonte principal de 300 mensagens recentes, autorizadas,
  anonimizadas e aprovadas manualmente; nunca serão redistribuídas.
- **Phishing Pot:** fonte externa de phishing em português. A licença do
  repositório é CC BY-NC 4.0.
- **Ubuntu-BR:** fonte pública externa de mensagens legítimas; a diferença
  temporal deverá acompanhar qualquer resultado.

As fontes públicas externas são opcionais e podem ser obtidas com o coletor
conservador. Verifique disponibilidade e condições de uso antes:

```powershell
python scripts/download_public_data.py phishing-pot
python scripts/download_public_data.py ubuntu-br --years 2023 2024 2025
```

O Catálogo da RNP **já foi coletado**. Somente para refazer deliberadamente a
coleta, use o script abaixo: ele **sobrescreve** `rnp.csv`, a auditoria e os
metadados existentes. O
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

O `scan` já foi executado e a planilha de candidatos já tem 300 linhas com
`incluir=1` (conferência de 02/10/2026). **Não execute novamente o `scan` agora:**
ele sobrescreveria a seleção já feita. Para uma nova exportação, o comando seria:

```powershell
python scripts/prepare_legitimate_mailbox.py scan --input 'C:\Users\giuli\Downloads\takeout-20261002T161019Z-1-001\Takeout\Mail\TCC_Legítmos.mbox'
```

Na planilha `legitimos_candidatos.csv`, a pesquisadora confirmou a revisão de
privacidade e autorizou `revisado_privacidade=1` nas 504 linhas. Somente 300
linhas com `status_preparo=candidato` têm também `incluir=1`; são essas que
entrarão na base final. Se excluir alguma, substitua por outra linha candidata
e revise o texto anonimizado novamente. O programa exige exatamente 300 linhas
com ambos os campos iguais a `1`. A coluna `categoria` é descritiva; o rótulo
legítimo `label=0` será atribuído automaticamente no arquivo final. Gere a base:

```powershell
python scripts/prepare_legitimate_mailbox.py finalize
```

O arquivo `legitimos.csv` entra no treinamento, mas não deve ser publicado.
Também não publique o corpus processado nem relatórios com textos ou erros.
Não forneça senhas e mantenha registro das autorizações recebidas.
