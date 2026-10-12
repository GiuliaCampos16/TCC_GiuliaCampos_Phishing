# Guia de estudo e verificação do projeto

Este roteiro foi escrito para você compreender o TCC, explicar cada decisão ao
orientador e identificar problemas antes de executar os experimentos definitivos.
Não é necessário dominar tudo de uma vez. Siga a ordem abaixo e só avance quando
conseguir responder às perguntas de verificação de cada etapa.

O fluxo do software é:

```text
fontes brutas -> prepare -> corpus.csv -> train -> modelo salvo
                                  |              |
                                  +-> evaluate <-+
                                  |       |
                                  |       +-> métricas, predições e erros
                                  +-> BERTimbau no Colab

texto ou .eml -> predict/Streamlit -> classe e probabilidade
```

Mapa dos arquivos principais:

- `prepare.py`: constrói o corpus e impede vazamento de campanhas;
- `email_parser.py` e `anonymize.py`: extraem e preparam o texto do e-mail;
- `models.py`: treina Naive Bayes, Regressão Logística e SVM;
- `bert_model.py`: treina e avalia o BERTimbau;
- `llm_model.py`: código exploratório preservado para trabalhos futuros;
- `evaluation.py`: métricas, incerteza, estresse e McNemar;
- `cli.py`: reúne as funções nos comandos `tcc-phishing`;
- `streamlit_app.py`: demonstração local;
- `monografia/`: texto científico, bibliografia e PDF;
- `tests/`: exemplos pequenos do comportamento esperado.

## 1. Comece pelo problema científico

Leia primeiro a introdução e a metodologia em `monografia/capitulos/01-introducao.tex`
e `monografia/capitulos/04-metodologia.tex`.

Você precisa conseguir explicar, com suas palavras:

1. **Objeto:** classificação binária de e-mails em legítimo (`0`) ou phishing (`1`).
2. **Pergunta principal:** o BERTimbau reduz os phishings classificados
   incorretamente como legítimos quando comparado aos métodos clássicos?
3. **Variável de maior interesse:** recall da classe phishing. Um falso negativo
   é um golpe previsto como legítimo.
4. **Hipótese não obrigatória:** BERTimbau pode melhorar o resultado, mas um
   empate ou desempenho inferior também é um resultado científico válido.
5. **Limite:** o núcleo do TCC analisa o e-mail recebido. Navegação em páginas,
   execução de JavaScript, agentes autônomos e integração com Gmail ficam fora.

Perguntas de verificação:

- Por que um e-mail urgente não é automaticamente phishing?
- Qual é a diferença entre um recurso persuasivo e uma ação solicitada?
- Por que o trabalho não pode prometer que o modelo moderno vencerá?

## 2. Entenda somente o necessário sobre a anatomia de um e-mail

Estude os conceitos MIME, cabeçalhos e corpo de mensagem. Depois leia
`src/tcc_phishing/email_parser.py`.

Conceitos mínimos:

- O assunto e o corpo serão usados como entrada textual dos classificadores.
- Uma mensagem MIME pode ter texto simples, HTML e anexos.
- O parser precisa extrair texto simples ou texto visível do HTML sem navegar.
- O parser nunca abre links nem executa anexos ou JavaScript.

Verifique no código onde assunto e corpo são extraídos. O módulo `features.py`
contém uma exploração de sinais técnicos para trabalho futuro e não precisa ser
estudado para executar o protocolo principal.

## 3. Estude privacidade e anonimização

Leia `src/tcc_phishing/anonymize.py` e os testes correspondentes. Entenda quais
expressões regulares mascaram e-mail, telefone, CPF, URL e outros identificadores.

Ponto importante: anonimização automática é uma redução de risco, não garantia.
Cada e-mail legítimo privado deve ser revisado antes de entrar no treinamento.
Os textos não serão publicados, mesmo depois da revisão, e nunca serão
versionados.

Checklist:

- Os dados brutos estão fora do Git?
- Se estiverem no projeto, você aceita a sincronização pelo OneDrive? O `.gitignore` não a bloqueia.
- As URLs e os identificadores pessoais foram substituídos por marcadores?
- Nome, remetente, destinatário, telefone e identificadores foram auditados?
- A licença permite o uso planejado e a forma de divulgação?

## 4. Entenda as fontes e os rótulos

Leia `data/README.md`, `configs/default.yaml` e `scripts/download_public_data.py`.
Monte uma planilha de auditoria com, no mínimo:

| Campo | O que registrar |
|---|---|
| fonte | RNP, legítimos privados, Phishing Pot ou Ubuntu-BR |
| classe | legítimo ou phishing |
| período | datas inicial e final |
| formato | EML, mbox ou texto/OCR |
| quantidade bruta | antes de qualquer filtro |
| idioma | quantidade identificada como português |
| duplicatas | exatas e por campanha removidas |
| quantidade final | após todos os filtros |
| licença/termos | versão e data da verificação |
| limitações | ausência de cabeçalhos, viés de fonte etc. |

Confirme manualmente uma amostra de rótulos. Uma mensagem enganosa sem tentativa
de obter ação, dado ou acesso pode ser melhor descrita como hoax. Documente o
critério adotado para casos ambíguos.

Risco metodológico central: se todo phishing vier de uma fonte e todo legítimo de
outra, o modelo pode aprender a reconhecer a fonte, não o golpe. A diversidade da
coleção legítima, a remoção do aviso padronizado da RNP e os testes externos
reduzem esse risco, mas não o eliminam. O recall do Phishing Pot e a taxa de
falsos positivos do Ubuntu-BR devem ser reportados separadamente.

## 5. Entenda deduplicação, campanhas e vazamento

Leia `assign_campaigns` e `grouped_split` em `src/tcc_phishing/prepare.py`.

- Duplicata exata: o texto normalizado gera o mesmo hash.
- Quase duplicata: TF-IDF de caracteres e similaridade aproximam variações de um
  mesmo template.
- Campanha: grupo de mensagens muito semelhantes que deve permanecer inteiro em
  treino, validação ou teste.
- Vazamento: ocorre se o modelo encontra no teste uma variação quase idêntica do
  que viu no treinamento.

Após preparar o corpus, verifique:

```powershell
python -c "import pandas as pd; d=pd.read_csv('data/processed/corpus.csv'); print(pd.crosstab(d['split'],d['label'])); m=d[d['split']!='external']; print(m.groupby('campaign_id')['split'].nunique().max())"
```

O comando filtra `split != 'external'`, pois os IDs de campanha da base externa
são gerados separadamente e podem coincidir com IDs da base principal. Na base
principal, o último valor deve ser `1`. Inspecione ainda as maiores campanhas e exemplos
próximos do limiar de similaridade. O agrupamento automático precisa de auditoria.

## 6. Aprenda os modelos clássicos primeiro

Leia `src/tcc_phishing/models.py` nesta ordem:

1. `build_model("nb")`: TF-IDF de palavras seguido de Multinomial Naive Bayes;
2. `build_model("logreg")`: TF-IDF seguido de Regressão Logística;
3. `build_model("svm")`: TF-IDF de palavras e caracteres, SVM linear e calibração.

Conceitos a estudar:

- Bag-of-Words, TF-IDF, n-gramas de palavras e caracteres;
- hipótese de independência do Naive Bayes;
- margem e hiperplano de uma SVM linear;
- regressão logística e probabilidade;
- calibração de probabilidade;
- validação cruzada e calibração.

## 7. Domine a matriz de confusão e as métricas

Leia `src/tcc_phishing/evaluation.py`. Considere phishing como classe positiva:

| Real / previsto | legítimo | phishing |
|---|---:|---:|
| legítimo | verdadeiro negativo | falso positivo |
| phishing | **falso negativo** | verdadeiro positivo |

Estude e saiba interpretar:

- precisão: entre os alertas, quantos eram golpes;
- recall: entre os golpes, quantos foram detectados;
- F1: média harmônica de precisão e recall;
- macro-F1: dá o mesmo peso às duas classes;
- PR-AUC: resume a troca precisão/recall e é útil com desbalanceamento;
- acurácia balanceada: média do desempenho por classe;
- intervalo bootstrap: mostra incerteza da estimativa;
- McNemar: compara erros pareados de dois modelos no mesmo teste.

Nunca conclua apenas pela acurácia. No cenário com 13% de phishing, prever tudo
como legítimo já produziria 87% de acurácia e recall zero. Os 13% são um cenário
de estresse, não uma estimativa da prevalência real.

## 8. Só então estude BERTimbau

Para BERTimbau, estude tokenização, embeddings contextuais, atenção, fine-tuning,
truncamento em 512 tokens e uso de GPU. Leia `src/tcc_phishing/bert_model.py`.

Use Colab com Python 3.11/3.12 e GPU para esse experimento. Qwen, zero-shot,
few-shot e quantização ficam para uma continuação futura e não precisam ser
estudados para executar o protocolo atual.

## 9. Faça a demonstração sintética

Crie um ambiente e instale o projeto:

```powershell
& 'C:\Users\giuli\AppData\Local\Python\bin\python.exe' -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[app,dev,data]"
```

Execute os testes e o fluxo de demonstração:

```powershell
python -m pytest
python scripts/create_demo_data.py
tcc-phishing prepare --config configs/demo.yaml
tcc-phishing train --data data/demo/corpus.csv --model nb --output artifacts/demo-nb.joblib
tcc-phishing evaluate --data data/demo/corpus.csv --model artifacts/demo-nb.joblib --output reports/generated/demo-nb --bootstrap 100
tcc-phishing predict --model artifacts/demo-nb.joblib --text "Sua senha expira hoje; confirme agora"
streamlit run streamlit_app.py
```

Confira `metrics.json`, `predictions.csv` e `errors.csv`. Resultados dessa base
sintética validam o encadeamento do software, não a hipótese científica.
No Streamlit, altere o campo lateral do artefato para `artifacts/demo-nb.joblib`;
o padrão `artifacts/svm.joblib` ainda não existe após somente a demonstração.

## 10. Execute o protocolo real sem olhar o teste

1. Verifique termos/licenças e registre a data dessa verificação.
2. Baixe as fontes em `data/raw/`, sem abrir links ou anexos.
3. Faça uma auditoria inicial dos rótulos e da privacidade.
4. Execute `prepare` uma vez e salve a configuração e o hash do corpus.
5. Audite contagens, idioma, duplicatas, campanhas e distribuição dos splits.
6. Use treino e validação para todas as decisões e hiperparâmetros.
7. Congele o protocolo antes de abrir os resultados de teste.
8. Treine NB, Regressão Logística, SVM e BERTimbau com sementes registradas.
9. Avalie todos no mesmo teste e guarde predições por `record_id`.
10. Calcule métricas, intervalos e McNemar nas comparações principais.
11. Faça avaliação externa por fonte e período.
12. Leia individualmente falsos negativos e falsos positivos.
13. Revise manualmente ao menos 100 mensagens para recursos persuasivos e ações.
14. Preencha o capítulo de resultados somente com números reproduzidos por código.

## 11. Mantenha um diário experimental

Para cada execução, registre:

```text
data/hora:
commit ou versão do código:
configuração e semente:
hash/versão do corpus:
modelo e checkpoint:
hardware e versões das bibliotecas:
tempo de treino/inferência:
métricas de validação:
métricas de teste (somente após congelar o protocolo):
arquivos de saída:
observações e falhas:
```

Isso evita escolher retrospectivamente apenas a melhor execução e permite que a
banca entenda exatamente como cada tabela foi obtida.

## 12. Checklist para conversar com o orientador

Antes da próxima reunião, consiga responder:

- Quais mensagens contam como phishing e como casos ambíguos serão tratados?
- Quantas mensagens portuguesas válidas existem por fonte, classe e período?
- O mínimo de 300 por classe foi atingido após deduplicação?
- Como foi comprovado que uma campanha não cruza os splits?
- Por que recall e F1 de phishing são as métricas principais?
- Como a fonte externa testa generalização e quais vieses permanecem?
- Como mensagens longas são truncadas no BERTimbau?
- Quais dados podem ou não ser publicados?
- Qual é o custo computacional real de cada abordagem?
- Que resultado faria você rejeitar a hipótese de vantagem dos modelos modernos?

## 13. O que ainda depende de decisões ou recursos externos

O código está preparado, mas estas partes não podem ser concluídas de forma
honesta antes da coleta e da execução:

- contagem final de mensagens portuguesas válidas;
- validação de rótulos e licenças na data da coleta;
- treinamento com GPU do BERTimbau;
- valores das tabelas, figuras e testes estatísticos;
- dados do orientador, folha de aprovação e modelo oficial da UERJ;
- decisão do orientador sobre uso opcional de API paga.

Até esses itens existirem, mantenha os resultados como texto de planejamento e
não transforme números de demonstração em conclusões da monografia.
