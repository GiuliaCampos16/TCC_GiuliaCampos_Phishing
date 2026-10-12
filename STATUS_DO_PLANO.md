# Estado de implementação do plano

Data da revisão: 2 de outubro de 2026.

O escopo principal foi simplificado para comparar Multinomial Naive Bayes,
Regressão Logística, SVM e BERTimbau. Qwen, agentes e fusão com atributos
técnicos ficam como trabalhos futuros.

## Implementado e verificado

- Estrutura provisória da monografia em LaTeX, com resumo, abstract, capítulos,
  referências e apêndices.
- Parser seguro de EML, mbox, texto e CSV, sem abrir links ou executar conteúdo.
- Anonimização, filtro de idioma, deduplicação exata, agrupamento por campanha e
  split fixo 70/15/15 por grupo.
- Parser textual de cabeçalhos, corpo simples e HTML, sem executar conteúdo.
- Regras descritivas separando persuasão de ação solicitada.
- TF-IDF + Naive Bayes, Regressão Logística e TF-IDF de palavras/caracteres +
  SVM calibrada.
- Adaptador para fine-tuning e avaliação do BERTimbau.
- Recall/F1 de phishing, precisão, macro-F1, PR-AUC, acurácia balanceada, matriz
  de confusão, bootstrap, cenário de 13% e McNemar.
- Avaliação externa separada por fonte: recall para fonte só de phishing e taxa
  de falsos positivos para fonte só legítima.
- Exportação de falsos negativos/falsos positivos e planilha para revisão manual.
- CLI principal com `prepare`, `train`, `evaluate`, `compare`, `predict`, BERT e revisão.
- Aplicativo Streamlit, configuração Windows/Colab e coletor conservador de dados.
- Corpus sintético isolado para verificar o fluxo sem contaminar o estudo.
- Testes automatizados e execução ponta a ponta do modelo NB em base sintética.
- Coleta auditável de 300 mensagens textuais de phishing da RNP, com 13
  duplicatas exatas excluídas.
- Importador em duas etapas para anonimizar e revisar e-mails legítimos privados.
- MBOX legítimo exportado e varrido: 504 mensagens lidas, 400 candidatas após
  filtros e reserva; 300 candidatas mais recentes marcadas com `incluir=1`.

## Implementado, mas ainda não executado no corpus científico

- Geração de `legitimos.csv`: a pesquisadora confirmou a revisão de privacidade;
  as 504 linhas foram marcadas com `revisado_privacidade=1` e exatamente 300
  candidatas estão prontas para `finalize`. O CSV final ainda não foi criado.
- Coleta e filtragem das fontes externas Phishing Pot e Ubuntu-BR.
- Treinamento definitivo dos modelos clássicos.
- Fine-tuning do BERTimbau em GPU.
- Testes externos Phishing Pot/Ubuntu-BR, intervalos finais e McNemar.
- Revisão humana de pelo menos 100 mensagens.
- Geração das tabelas e matrizes definitivas.

Esses itens dependem dos dados reais, de auditoria dos rótulos/licenças e, para
os modelos profundos, de GPU. Executá-los agora com dados sintéticos produziria
números tecnicamente válidos, mas cientificamente inadequados.

## Dependências externas ou decisões pendentes

- Confirmar o modelo oficial, as normas e os elementos pré-textuais exigidos pela
  UERJ; o PDF fornecido continua sendo apenas referência visual provisória.
- Confirmar banca e datas; o nome do orientador já está preenchido em LaTeX.
- Validar com o orientador o critério operacional de phishing e casos de hoax.
- Confirmar, na data da coleta, licença e condições de uso de cada fonte.
- Confirmar com o orientador que modelos generativos permanecerão como trabalhos futuros.

## Evidência de verificação local

- Instalação editável com extras de aplicação e testes concluída.
- Suíte automatizada aprovada.
- Corpus sintético: 36 mensagens, 18 por classe, dividido em 24 treino, 6
  validação e 6 teste.
- Treino, carregamento, avaliação e predição concluídos para NB na demonstração.
- Código compilado pelo Python sem erros de sintaxe.

Os módulos exploratórios de atributos técnicos, fusão e Qwen foram preservados
no repositório para eventual continuação, mas não fazem parte da pergunta, dos
experimentos nem dos resultados exigidos no TCC atual.

Os resultados da demonstração ficam em diretórios ignorados pelo Git e não devem
ser copiados para o Capítulo 6.
