# Roteiro da apresentação do anteprojeto

**Título do trabalho:** Detecção de phishing em e-mails em português: uma avaliação de modelos de linguagem.

**Autora:** Giulia Campos de Souza. **Orientador:** Prof. Thiago Medeiros Carvalho. **Instituição:** Universidade do Estado do Rio de Janeiro.

**Apresentação:** 23 de outubro de 2026. **Tempo disponível:** aproximadamente 10 minutos. **Conteúdo planejado:** 9 minutos, com 1 minuto de margem para transições e pequenos atrasos.

Baseado no [anteprojeto atualizado](pre_projeto.pdf). Este roteiro dá prioridade ao problema, à arquitetura e à construção da base de e-mails em português. As etapas de preparação das mensagens já realizadas são distinguidas dos experimentos que ainda serão feitos.

## Como transformar o roteiro em slides

Copie para cada slide apenas o campo **Conteúdo no slide**, adaptando-o à sugestão visual. Quando houver tabela ou fluxograma, ele pode substituir parte dos tópicos para evitar excesso de texto. A **Mensagem principal** orienta o que o público deve compreender; as **Notas de fala** servem para ensaiar e não devem ser copiadas integralmente para a tela. Os tempos são aproximados e pressupõem explicar as ideias sem ler novamente todos os tópicos.

Preserve o título atual da capa. Os modelos generativos adicionais ainda não foram escolhidos; a apresentação os descreve como parte da avaliação planejada. As contagens da base são resultados da preparação dos dados, e não resultados de desempenho dos classificadores. Exemplos de mensagens nos slides devem ser fictícios, sem textos pessoais ou links reais de golpes.

## Distribuição do tempo

| Slide | Tema | Tempo |
|---|---|---|
| 01 | Capa | 20 s |
| 02 | Motivação | 45 s |
| 03 | Proposta e objetivos | 50 s |
| 04 | Fundamentação da proposta | 55 s |
| 05 | Trabalhos relacionados | 45 s |
| 06 | Funcionamento do sistema | 55 s |
| 07 | Construção da base — fontes e seleção | 65 s |
| 08 | Construção da base — preparação e organização | 70 s |
| 09 | Avaliação e seleção das abordagens | 55 s |
| 10 | Cronograma | 35 s |
| 11 | Contribuições esperadas e estágio atual | 40 s |
| 12 | Bibliografia | 5 s |
| **Total de conteúdo** | | **540 s — 9 min** |
| **Margem para transições** | | **60 s — 1 min** |

## Slide 01 — Capa

**Tempo sugerido:** 20 segundos.

**Mensagem principal:** Investigar a identificação de phishing em português por métodos tradicionais e modelos de linguagem.

**Conteúdo no slide:**

- Detecção de phishing em e-mails em português: uma avaliação de modelos de linguagem
- Giulia Campos de Souza.
- Orientador: Prof. Thiago Medeiros Carvalho.
- Universidade do Estado do Rio de Janeiro (UERJ) — Faculdade de Engenharia — 23/10/2026.

**Sugestão visual:**

Usar o logotipo institucional, o título e os dados de autoria. Dar destaque ao título; a explicação sobre o estudo fica para os próximos slides.

**Notas de fala:**

Olá, meu nome é Giulia. Meu trabalho investiga a detecção de phishing em e-mails em português. Vou apresentar o problema, as abordagens que pretendo comparar e, principalmente, como foi construída a base de mensagens que será usada na pesquisa.

---

## Slide 02 — Motivação

**Tempo sugerido:** 45 segundos.

**Mensagem principal:** Uma mensagem pode parecer confiável e ainda tentar induzir o destinatário a uma ação prejudicial.

**Conteúdo no slide:**

- Phishing usa uma aparência de comunicação legítima para aplicar um golpe.
- O pedido pode envolver dados pessoais, pagamentos ou acesso a links.
- Palavras como “urgente” também aparecem em mensagens verdadeiras.
- Precisamos reconhecer golpes sem gerar excesso de alarmes falsos.

**Sugestão visual:**

Colocar lado a lado dois exemplos fictícios e curtos: “Urgente: envie o trabalho pelo portal da disciplina” e “Urgente: informe sua senha para evitar o bloqueio”. Destacar a ação solicitada. Identificar os exemplos como ilustrativos; essas frases, isoladamente, não comprovam a legitimidade ou a fraude.

**Notas de fala:**

O phishing tenta convencer uma pessoa a realizar uma ação prejudicial, fazendo a mensagem parecer legítima. Mas não basta procurar palavras como “urgente”. Um professor pode pedir uma entrega urgente e isso ser verdadeiro. Por outro lado, uma mensagem pode usar linguagem tranquila para pedir dados sensíveis. O desafio é analisar os indícios presentes no texto e verificar quais abordagens reconhecem melhor esses casos. Também precisamos observar os erros: deixar passar um golpe é preocupante, mas acusar mensagens legítimas com frequência também atrapalha o usuário.

**Referências para o rodapé:** Base conceitual: Chiew, Yong e Tan (2018) [4].

---

## Slide 03 — Proposta e objetivos

**Tempo sugerido:** 50 segundos.

**Mensagem principal:** Comparar abordagens para entender quando elas reconhecem phishing e em quais mensagens se confundem.

**Conteúdo no slide:**

- Pergunta: em que condições modelos de linguagem leves identificam phishing em português?
- Organizar uma base com mensagens legítimas e de phishing.
- Comparar métodos tradicionais, BERTimbau e modelos generativos leves.
- Examinar golpes não detectados e mensagens legítimas acusadas por engano.

**Sugestão visual:**

Exibir a pergunta no centro e três objetivos ao redor: “Preparar a base”, “Comparar abordagens” e “Entender os erros”.

**Notas de fala:**

O objetivo geral é desenvolver e avaliar técnicas de detecção de phishing em e-mails em português. A pergunta é em que condições modelos de linguagem leves conseguem identificar essas mensagens, em comparação com métodos tradicionais. Para investigar isso, primeiro precisamos de uma base organizada e com a classificação conhecida de cada exemplo. Depois, as abordagens serão avaliadas com as mesmas mensagens de teste. O resultado esperado é uma comparação que mostre tanto a capacidade de encontrar golpes quanto os casos em que cada abordagem se confunde.

---

## Slide 04 — Fundamentação da proposta

**Tempo sugerido:** 55 segundos.

**Mensagem principal:** As abordagens tratam o texto de formas diferentes, mas respondem à mesma pergunta: legítimo ou phishing?

**Conteúdo no slide:**

- PLN (Processamento de Linguagem Natural): análise automática de textos.
- Tradicionais: Naive Bayes, Regressão Logística e SVM (máquina de vetores de suporte).
- BERTimbau: representa as palavras considerando o contexto da mensagem.
- LLMs (Large Language Models): modelos de linguagem de grande porte, aqui em versões generativas leves.

**Sugestão visual:**

Organizar três cartões: “Tradicionais: padrões de palavras”, “BERTimbau: palavras em contexto” e “Generativos: classificação por instrução”. Mostrar que todos levam às saídas “legítimo” ou “phishing”.

**Notas de fala:**

Processamento de Linguagem Natural é a área que permite analisar textos automaticamente. Nos métodos tradicionais, o texto é transformado em números e o modelo aprende padrões associados às duas classes. SVM vem do inglês Support Vector Machine. O BERTimbau usa a arquitetura BERT, de Bidirectional Encoder Representations from Transformers, e representa palavras em contexto. Já as LLMs generativas podem receber uma instrução para ler o e-mail e informar sua classificação. A seleção das versões leves considerará o português e os recursos necessários para executá-las. Os modelos generativos específicos ainda serão escolhidos.

**Referências para o rodapé:** Métodos clássicos: Scaravelli et al. (2019) [1]. Modelos contextuais: Devlin et al. (2019) [2] e Souza, Nogueira e Lotufo (2020) [3].

---

## Slide 05 — Trabalhos relacionados

**Tempo sugerido:** 45 segundos.

**Mensagem principal:** O estudo parte de referências existentes e investiga uma base própria de e-mails em português.

**Conteúdo no slide:**

- PHISHING-PT (2019): base em português e comparação de classificadores tradicionais.
- BERT (2019): representações de palavras que levam em conta o contexto.
- BERTimbau (2020): modelos BERT pré-treinados para o português brasileiro.
- Este trabalho: base própria, comparação de abordagens e análise dos erros.

**Sugestão visual:**

Usar uma linha do tempo curta com três referências e um quadro ao lado: “Nossa investigação”. Evitar uma seta que sugira que BERT e BERTimbau foram desenvolvidos a partir do PHISHING-PT.

**Notas de fala:**

O PHISHING-PT é uma referência importante porque estudou a classificação de e-mails de phishing em português e avaliou métodos tradicionais. Entre eles estão Naive Bayes, Regressão Logística e SVM, que também aparecem na nossa comparação. O BERT e o BERTimbau dão a fundamentação para analisar o contexto das palavras. Neste estudo, esses trabalhos ajudam a orientar as escolhas, mas a investigação usa uma base própria e inclui a avaliação de modelos generativos leves. A revisão bibliográfica ainda será ampliada com estudos mais recentes.

**Referências para o rodapé:** Scaravelli et al. (2019) [1]; Devlin et al. (2019) [2]; Souza, Nogueira e Lotufo (2020) [3].

---

## Slide 06 — Funcionamento do sistema

**Tempo sugerido:** 55 segundos.

**Mensagem principal:** A arquitetura conecta a preparação dos dados à comparação das classificações produzidas pelos modelos.

**Conteúdo no slide:**

- Coletar textos de phishing e mensagens legítimas.
- Preparar os textos e organizar a base em português.
- Separar exemplos para treinamento, validação e teste.
- Preparar as abordagens e avaliar suas respostas nas mensagens de teste.

**Sugestão visual:**

Fluxograma conceitual para redesenhar no slide, preferencialmente em duas linhas. As caixas representam etapas do estudo, sem detalhes de implementação.

```mermaid
flowchart LR
    A["Coleta das mensagens"] --> B["Preparação dos textos"]
    B --> C["Base em português"]
    C --> D["Divisão dos dados"]
    D -->|"Treinamento e validação"| E["Preparação das abordagens"]
    D -->|"Teste reservado"| F["Classificação e avaliação"]
    E --> F
    F --> G["Métricas e análise dos erros"]
```

Na apresentação, destacar as três primeiras etapas para acompanhar a explicação da construção da base nos próximos slides.

**Notas de fala:**

O sistema começa com duas fontes de mensagens: exemplos de phishing e e-mails legítimos. Os textos passam por uma preparação para selecionar o português, tratar dados pessoais e remover repetições. Em seguida, a base é dividida. O treinamento serve para aprender, e a validação ajuda a decidir configurações. O teste fica reservado para o final. Nos métodos tradicionais e no BERTimbau haverá treinamento ou ajuste; os modelos generativos serão usados por meio de instruções. Ao final, as respostas serão comparadas às classes conhecidas das mensagens, e os erros serão examinados.

---

## Slide 07 — Construção da base — fontes e seleção

**Tempo sugerido:** 65 segundos.

**Mensagem principal:** A base principal combina phishing da RNP e mensagens legítimas pessoais selecionadas e revisadas.

**Conteúdo no slide:**

- Phishing: Catálogo de Fraudes da Rede Nacional de Ensino e Pesquisa (RNP).
- Legítimos: e-mails pessoais selecionados e revisados manualmente.
- Selecionados para preparação: 300 registros de phishing e 300 legítimos.
- Base preparada: 597 mensagens — 297 de phishing e 300 legítimas.

**Sugestão visual:**

Apresentar os dois percursos em colunas. A tabela abaixo pode substituir os tópicos numéricos; não é necessário ler todas as contagens em voz alta.

| Etapa | Mensagens de phishing | Mensagens legítimas |
|---|---|---|
| Consulta ou leitura inicial | 313 registros inspecionados na RNP | 504 mensagens lidas do arquivo exportado |
| Seleção intermediária | 300 transcrições após retirar 13 repetições exatas | Lista limitada a 400 candidatas após filtros e seleção das recentes |
| Seleção destinada à preparação comum | 300 transcrições | 300 mensagens escolhidas e revisadas |
| Corpus preparado | 297 mensagens de phishing | 300 mensagens legítimas |

Usar uma faixa ao final: **297 + 300 = 597 mensagens**. “Corpus” significa a coleção de textos usada na pesquisa.

**Notas de fala:**

Para os exemplos de phishing, consultei o Catálogo de Fraudes da Rede Nacional de Ensino e Pesquisa, a RNP, começando pelos registros mais recentes. Foram inspecionados 313 registros; retiradas as repetições exatas, restaram 300 transcrições. Para os legítimos, usei mensagens pessoais exportadas em um arquivo. A leitura encontrou 504 mensagens. Após os filtros, a lista foi limitada a 400 candidatas e 300 foram selecionadas para revisão. Depois da preparação comum, o corpus ficou com 297 mensagens de phishing e 300 legítimas. Esses números mostram etapas diferentes da coleta. Como a RNP fornece transcrições, a comparação principal será baseada no texto das mensagens.

**Referências para o rodapé:** Fonte pública principal: Catálogo de Fraudes da RNP [5]. Contagens: anteprojeto atualizado e corpus preparado do projeto.

---

## Slide 08 — Construção da base — preparação e organização

**Tempo sugerido:** 70 segundos.

**Mensagem principal:** Uma base útil precisa reunir textos em português, preservar a privacidade e permitir uma avaliação sem cópias entre treino e teste.

**Conteúdo no slide:**

- Selecionar mensagens em português com texto suficiente para a análise.
- Mascarar informações pessoais e conferir os textos selecionados.
- Remover repetições e manter mensagens semelhantes no mesmo conjunto.
- Divisão atual: 417 para treinamento, 90 para validação e 90 para teste.

**Sugestão visual:**

Usar uma tabela simples com as etapas e sua finalidade:

| Etapa | Para que serve |
|---|---|
| Seleção do idioma e do texto | Concentrar o estudo em e-mails em português que possam ser analisados |
| Proteção de dados pessoais | Substituir identificadores por marcadores e conferir os textos |
| Remoção de cópias e agrupamento | Evitar que versões quase iguais apareçam em partes diferentes da base |
| Organização e divisão | Registrar a classe e a origem e separar treinamento, validação e teste |

Abaixo da tabela, mostrar três blocos: **Treinamento: 417 (~70%) → aprender**; **Validação: 90 (~15%) → escolher configurações**; **Teste: 90 (~15%) → avaliar ao final**.

**Notas de fala:**

Preparar a base não é apenas juntar mensagens. É necessário selecionar os textos em português e conferir se o conteúdo é adequado para a análise. Os identificadores pessoais são mascarados, e os e-mails pessoais não serão publicados. Também removemos cópias e agrupamos mensagens muito semelhantes. Se uma versão de um golpe estivesse no treinamento e outra quase igual no teste, o resultado poderia parecer melhor do que realmente é. A base organizada registra o texto, sua classe, sua origem e a divisão a que pertence. Hoje são 417 mensagens para treinamento, 90 para validação e 90 para teste, a partir da proporção aproximada de 70%, 15% e 15%. A conferência desses grupos continuará antes dos experimentos definitivos.

---

## Slide 09 — Avaliação e seleção das abordagens

**Tempo sugerido:** 55 segundos.

**Mensagem principal:** A comparação considerará golpes detectados, alarmes falsos e a capacidade de classificar mensagens de outras origens.

**Conteúdo no slide:**

- Mesmo conjunto de teste; configurações escolhidas antes da avaliação final.
- Recall: golpes detectados; precisão: alertas corretos; F1: combinação das duas medidas.
- Análise dos erros e testes externos previstos: Phishing Pot e Ubuntu-BR.
- Seleção das LLMs: adequação ao português e recursos necessários para execução.

**Sugestão visual:**

Mostrar duas perguntas em destaque: “Quantos golpes passaram?” e “Quantos legítimos foram acusados?”. Ao lado, um quadro “Testes externos previstos”: Phishing Pot → mensagens de phishing; Ubuntu-BR → mensagens legítimas.

**Notas de fala:**

A comparação usará as mesmas mensagens de teste. O recall indica quantos golpes foram encontrados; a precisão indica quantos alertas estavam corretos; e a F1 combina essas medidas. Também serão lidos os erros para entender o que confundiu os modelos. Para investigar se o desempenho se mantém em outras origens, estão previstos testes com phishing do Phishing Pot e mensagens legítimas da lista Ubuntu-BR, um arquivo público de discussões da comunidade Ubuntu em português. Essas fontes ainda não compõem a base principal. As LLMs adicionais serão selecionadas considerando o português e os recursos disponíveis, antes da avaliação final.

**Referências para o rodapé:** Fontes externas previstas: Phishing Pot [6] e arquivo Ubuntu-BR [7].

---

## Slide 10 — Cronograma

**Tempo sugerido:** 35 segundos.

**Mensagem principal:** A base já está preparada; os próximos passos são revisar o protocolo, realizar os experimentos e discutir os resultados.

**Conteúdo no slide:**

- Outubro/2026: apresentação do anteprojeto e revisão dos dados.
- Novembro–dezembro/2026: revisão bibliográfica, métodos tradicionais e demonstração local.
- Janeiro–fevereiro/2027: BERTimbau, LLMs leves, testes externos e análise dos erros.
- Março–abril/2027: consolidação e redação final, conforme o prazo oficial de 2026/2.

**Sugestão visual:**

Criar uma linha do tempo com os quatro períodos, identificada como **planejamento provisório**. Acrescentar, abaixo: “Apresentação: 23/10/2026. Prazo final de entrega: sujeito à confirmação do calendário oficial da disciplina.” A escrita da monografia acontece ao longo de todo o período.

**Notas de fala:**

A apresentação do anteprojeto será em 23 de outubro. A partir da base preparada, as próximas etapas envolvem conferir o protocolo e os dados, realizar os experimentos e analisar os erros. O planejamento distribui os modelos tradicionais no fim de 2026 e os modelos de linguagem no início de 2027. A escrita acompanhará essas etapas. Os meses apresentados são provisórios: a entrega seguirá o prazo oficial da disciplina para 2026/2.

---

## Slide 11 — Contribuições esperadas e estágio atual

**Tempo sugerido:** 40 segundos.

**Mensagem principal:** O trabalho pretende produzir evidências sobre o que cada abordagem consegue reconhecer nos e-mails em português.

**Conteúdo no slide:**

- Já realizado: coleta, seleção e preparação da base de 597 mensagens.
- Próximas etapas: conferir o protocolo e avaliar os modelos com dados reais.
- Contribuição esperada: comparar abordagens e explicar os principais tipos de erro.
- Entrega prevista: documentação da base, procedimento de avaliação e demonstração local.

**Sugestão visual:**

Dividir o slide em duas colunas: “Já realizado” e “A investigar”. Colocar a contagem da base na primeira e a comparação dos modelos na segunda. Não usar gráficos de desempenho, pois ainda não existem resultados científicos do corpus real.

**Notas de fala:**

Até aqui, a principal entrega é a base preparada. Ainda serão concluídas as verificações metodológicas e realizados os experimentos comparativos com os dados reais. Ao final, espero mostrar quais abordagens detectam melhor os golpes, quais geram alarmes falsos e quais mensagens continuam difíceis de classificar. Também serão documentadas as limitações: por exemplo, as duas classes da base principal vêm de origens diferentes. A documentação e a demonstração local ajudarão a apresentar o estudo, preservando os textos pessoais.

---

## Slide 12 — Bibliografia

**Tempo sugerido:** 5 segundos.

**Mensagem principal:** As referências sustentam as escolhas metodológicas e identificam as fontes das mensagens.

**Conteúdo no slide:**

- Scaravelli et al. (2019) — PHISHING-PT [1].
- Devlin et al. (2019) — BERT [2].
- Souza, Nogueira e Lotufo (2020) — BERTimbau [3].
- Chiew, Yong e Tan (2018) — revisão sobre phishing [4].

**Sugestão visual:**

Usar uma lista curta e legível. No rodapé, identificar as fontes de dados: Catálogo de Fraudes da RNP [5], Phishing Pot [6] e Ubuntu-BR [7]. As referências completas estão na seção de consulta deste roteiro.

**Notas de fala:**

Estas são as principais referências e fontes do projeto. Obrigada.

---

## Referências para montagem e consulta

As referências abaixo vêm da bibliografia do anteprojeto. Os números entre colchetes permitem identificar a fonte no rodapé dos slides; esta seção é material de consulta e não exige slides adicionais.

**[1]** SCARAVELLI, Lucas; IKEIZUME, Kenzo; NOGUEIRA, Rodrigo; LOCHTER, Johannes. *PHISHING-PT: Base de dados em português para filtragem automática de phishing em e-mail*. Conferências IADIS Ibero-Americanas WWW/Internet e Computação Aplicada, 2019, p. 109–115.

**[2]** DEVLIN, Jacob; CHANG, Ming-Wei; LEE, Kenton; TOUTANOVA, Kristina. *BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding*. Proceedings of NAACL-HLT, 2019, p. 4171–4186. [DOI do artigo](https://doi.org/10.18653/v1/N19-1423).

**[3]** SOUZA, Fábio; NOGUEIRA, Rodrigo; LOTUFO, Roberto. *BERTimbau: Pretrained BERT Models for Brazilian Portuguese*. Intelligent Systems. Springer, 2020, p. 403–417. [DOI do artigo](https://doi.org/10.1007/978-3-030-61377-8_28).

**[4]** CHIEW, Kang Leng; YONG, Kelvin Sheng Chek; TAN, Choon Lin. *A survey of phishing attacks: Their types, vectors and technical approaches*. Expert Systems with Applications, v. 106, 2018, p. 1–20. [DOI do artigo](https://doi.org/10.1016/j.eswa.2018.03.050).

**[5]** REDE NACIONAL DE ENSINO E PESQUISA. [Catálogo de Fraudes](https://catalogodefraudes.rnp.br/). Fonte dos exemplos de phishing da base principal.

**[6]** PEIXOTO, Ricardo F. [Phishing Pot](https://github.com/rf-peixoto/phishing_pot). Repositório de amostras de e-mails de phishing. Fonte prevista para testes externos, após seleção de mensagens adequadas em português.

**[7]** UBUNTU. [Arquivo da lista de discussão Ubuntu-BR](https://lists.ubuntu.com/archives/ubuntu-br/). Fonte prevista de mensagens legítimas para testes externos, após seleção e conferência.

