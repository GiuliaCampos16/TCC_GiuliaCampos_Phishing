# streamlit_app.py

Oferece demonstração local de classificação por texto ou upload EML.

[Código/arquivo original](../streamlit_app.py) · [Todos os módulos](AllModules.md) · [Convenções](CONVENCOES.md)

## Papel e workflow

Configura página/logging, coleta caminho do modelo e modo de entrada. Converte EML em ParsedEmail ou encapsula texto. Ao clicar Analisar, verifica artefato, extrai sinais técnicos, anonimiza, carrega modelo, prediz e exibe classe/probabilidade. O Streamlit reexecuta o arquivo em cada interação.

## Entradas e saídas

Entradas: texto/arquivo EML e artefato joblib no campo lateral. Saída: st.metric e avisos/erros da interface; logs sem conteúdo da mensagem. Padrão do artefato: artifacts/svm.joblib; para demo selecionar artifacts/demo-nb.joblib.

## Dependências e integração

Extra app (streamlit), pandas, parser, anonymize, features, models e logging_utils. Requer pacote instalado e modelo existente; não treina nem baixa modelos automaticamente.

Dependências internas detalhadas:

- [src/tcc_phishing/anonymize.py](src/tcc_phishing/anonymize.py.md)
- [src/tcc_phishing/email_parser.py](src/tcc_phishing/email_parser.py.md)
- [src/tcc_phishing/inference.py](src/tcc_phishing/inference.py.md)
- [src/tcc_phishing/logging_utils.py](src/tcc_phishing/logging_utils.py.md)
- [src/tcc_phishing/models.py](src/tcc_phishing/models.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `logging`, `pandas`, `pathlib`, `streamlit`, `tcc_phishing.anonymize`, `tcc_phishing.email_parser`, `tcc_phishing.inference`, `tcc_phishing.logging_utils`, `tcc_phishing.models`, `typing`.

## Funções e classes

Este arquivo não define funções/classes próprias; seu comportamento é o fluxo de inicialização descrito acima.

## Falhas, limites e reexecução

Artefato ausente exibe mensagem e registra WARNING. Falhas de parsing/inferência registram tipo e são relançadas para o tratamento do Streamlit. Logs são reconfigurados sem duplicação. Arquivo recebido não é salvo pelo aplicativo. Resultado é experimental e exige análise humana.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
streamlit run streamlit_app.py
```

Consulte o [TODO](../TODO.txt) para o estado da execução científica e próximos passos.
