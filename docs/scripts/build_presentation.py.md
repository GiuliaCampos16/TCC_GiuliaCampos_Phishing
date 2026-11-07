# scripts/build_presentation.py

Gera a apresentação editável OOXML, PDF e visão geral com 12 slides.

[Código/arquivo original](../../scripts/build_presentation.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

content preenche SLIDES com elementos de texto/formas/linhas/logo; notes_from_markdown extrai notas do roteiro existente. make_pptx escreve partes XML e relações ZIP e valida destinos. make_pdf gera TikZ/LaTeX em pasta temporária, executa XeLaTeX duas vezes, renderiza páginas via pdftoppm e monta visão geral com Pillow. main confere hashes de arquivos protegidos antes/depois.

## Entradas e saídas

Sem argumentos CLI. Entradas fixas em anteprojeto: logo UERJ, ROTEIRO_APRESENTACAO.md e arquivos protegidos usados nos hashes. Saídas: APRESENTACAO_ANTEPROJETO.pptx/.pdf e APRESENTACAO_VISAO_GERAL.png; fontes/logs de LaTeX em pasta temporária.

## Dependências e integração

Pillow, fontes em C:/Windows/Fonts (Arial), XeLaTeX/TikZ e pdftoppm no PATH, além de logging_utils. Pillow não está declarado em um extra dedicado; verificar instalação antes de executar. build_speaker_notes importa OUT/SLIDES/content/tex_escape daqui.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `PIL`, `__future__`, `hashlib`, `logging`, `pathlib`, `posixpath`, `re`, `shutil`, `subprocess`, `tcc_phishing.logging_utils`, `tempfile`, `xml.etree`, `xml.sax.saxutils`, `zipfile`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `slide(section: str, title: str \| None=None) -> dict` | Cria descrição do slide e a acrescenta a SLIDES. |
| `box(s, x, y, w, h, fill=WHITE, border=None, radius=0)` | Registra caixa/retângulo no modelo visual do slide. |
| `image(s, x, y, w, h)` | Registra posição e dimensões do logo no slide. |
| `line(s, x1, y1, x2, y2, color=BLUE, arrow=False, width=1.4)` | Registra linha ou seta entre coordenadas do slide. |
| `wrap(value: str, width: float, size: float, bold: bool) -> list[str]` | Quebra texto por largura usando medidas reais da fonte. |
| `text(s, x, y, w, value, size=20, color=NAVY, bold=False, align='left')` | Posiciona e registra texto diagramado no slide. |
| `tag(s, x, y, label, w=190, dark=False)` | Desenha etiqueta visual de seção/conteúdo. |
| `card(s, x, y, w, h, label, body, dark=False, size=20)` | Agrupa caixa, título e corpo em cartão de conteúdo. |
| `content()` | Preenche os 12 slides com o conteúdo fixo da apresentação. |
| `notes_from_markdown()` | Extrai notas de fala do roteiro e as associa aos slides. |
| `emu(n)` | Converte coordenadas para unidades OOXML. |
| `fill(color)` | Gera XML de preenchimento de forma. |
| `xfrm(e)` | Gera XML de transformação/posição do elemento. |
| `shape_xml(e, idx)` | Converte elemento visual em forma OOXML. |
| `rels(items)` | Gera XML de relações entre partes do arquivo PPTX. |
| `make_pptx(path)` | Escreve pacote PPTX e valida as referências internas. |
| `make_pptx.add(name, value, content_type=None)` | Adiciona uma parte ao ZIP do PPTX e registra seu content type. |
| `tex_escape(value)` | Escapa caracteres especiais para inserir texto em LaTeX. |
| `make_pdf(path)` | Renderiza slides em LaTeX/PDF e monta prévia PNG. |
| `main()` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código atual. A tipagem completa dos módulos antigos será feita nas etapas registradas no TODO.

## Falhas, limites e reexecução

Ferramenta ausente, erro LaTeX, relações inválidas, quantidade diferente de 12 ou hashes alterados interrompem. Os outputs são sobrescritos e temporários ficam disponíveis para inspeção. O título/conteúdo são fixos no código; atualizar ciência requer revisão editorial. Não foi regenerada nesta entrega.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python scripts/build_presentation.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
