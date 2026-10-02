# TCC — Detecção de phishing em e-mails em português

Este repositório contém o código experimental e o texto inicial da monografia **Detecção de phishing em e-mails em português: uma comparação entre métodos clássicos e BERTimbau**.

O projeto foi desenhado para executar os modelos clássicos em Windows/CPU e o
experimento com BERTimbau em uma GPU do Google Colab. Nenhum link, JavaScript ou
anexo encontrado nos e-mails é executado.

## Estado atual

- Parser seguro de `.eml`, `.mbox`, `.txt` e `.csv`.
- Anonimização, detecção de idioma, deduplicação e separação por campanha.
- Naive Bayes, Regressão Logística e SVM calibrada sobre representações TF--IDF.
- Adaptador para fine-tuning e avaliação do BERTimbau.
- Métricas, bootstrap, teste de McNemar e análise de erros.
- CLI, protótipo Streamlit, testes automatizados e monografia em LaTeX.

Os resultados numéricos ainda não são preenchidos no texto: dependem da coleta, auditoria e execução dos experimentos.

## Instalação local

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[app,dev]"
```

Neste computador, o interpretador que foi verificado está neste caminho. Use-o
para criar o ambiente caso o atalho `python` da Microsoft Store interfira:

```powershell
C:\Users\giuli\AppData\Local\Python\bin\python.exe -m venv .venv
```

Para experimentar todo o fluxo antes de obter as bases reais, gere o corpus
sintético de demonstração. Ele serve apenas para testar o software:

```powershell
python scripts/create_demo_data.py
tcc-phishing prepare --config configs/demo.yaml
tcc-phishing train --data data/demo/corpus.csv --model nb --output artifacts/demo-nb.joblib
tcc-phishing evaluate --data data/demo/corpus.csv --model artifacts/demo-nb.joblib --output reports/generated/demo-nb --bootstrap 100
tcc-phishing predict --model artifacts/demo-nb.joblib --text "Confirme sua senha imediatamente"
```

O roteiro para compreender e auditar o projeto está em
[GUIA_DE_ESTUDO.md](GUIA_DE_ESTUDO.md).

Para o Colab, instale os extras de modelos profundos:

```bash
pip install -e ".[app,bert]"
```

## Fluxo principal

1. Baixe as bases em diretórios separados, conforme [data/README.md](data/README.md).
2. Ajuste `configs/default.yaml` com os caminhos locais.
3. Prepare a base:

   ```powershell
   tcc-phishing prepare --config configs/default.yaml
   ```

4. Treine e avalie um modelo clássico:

   ```powershell
   tcc-phishing train --data data/processed/corpus.csv --model svm --output artifacts/svm.joblib
   tcc-phishing evaluate --data data/processed/corpus.csv --model artifacts/svm.joblib --output reports/generated/svm
   ```

5. Classifique texto ou um `.eml`:

   ```powershell
   tcc-phishing predict --model artifacts/svm.joblib --eml caminho/mensagem.eml
   tcc-phishing predict --model artifacts/svm.joblib --text "Atualize sua conta agora"
   ```

6. Agregue os relatórios na tabela principal:

   ```powershell
   python scripts/build_results_table.py
   ```

7. Execute o protótipo:

   ```powershell
   streamlit run streamlit_app.py
   ```

Use `tcc-phishing --help` e os `--help` dos subcomandos para ver todos os
parâmetros. O experimento BERTimbau está documentado em
[notebooks/README.md](notebooks/README.md). O código exploratório de Qwen e dos
modelos técnicos foi preservado, mas não integra o protocolo principal do TCC.

## Princípios metodológicos

- A classe positiva é sempre `phishing` (`1`).
- Duplicatas e campanhas semelhantes são agrupadas antes do split.
- O teste fica bloqueado durante treinamento e seleção de hiperparâmetros.
- Recall e F1 de phishing são as métricas principais; acurácia não é analisada isoladamente.
- O corpus principal usa 300 phishings textuais da RNP e 300 legítimos privados
  autorizados e revisados; cabeçalhos ausentes não são inventados.
- Phishing Pot e Ubuntu-BR são avaliados externamente e reportados por fonte.
- Dados brutos e artefatos com informações pessoais não entram no Git.

## Estrutura

- `src/tcc_phishing/`: implementação reutilizável.
- `configs/`: configuração das fontes e do protocolo.
- `tests/`: testes unitários e de integração curta.
- `notebooks/`: guia e notebook de inicialização do Colab.
- `monografia/`: texto LaTeX inicial e bibliografia.
- `data/`: somente instruções; dados reais permanecem ignorados.
