# scripts/build_presentation.py

Gera a apresentação editável OOXML, PDF e visão geral com 12 slides.

[Código/arquivo original](../../scripts/build_presentation.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

content chama doze auxiliares _build_*_slide na ordem original. Slide é TypedDict; elementos heterogêneos de serialização conservam campos documentados. make_pptx mantém partes XML/relações e valida alvos. make_pdf coordena _compose_slide_latex, _compile_slide_pdf (duas passagens) e _render_overview. configure_paths separa entradas e saídas; main confere hashes dos documentos protegidos.

## Entradas e saídas

Parâmetros opcionais: --source-dir (padrão anteprojeto), --output-dir (padrão anteprojeto) e --font-dir (padrão C:/Windows/Fonts). Entradas: logo, roteiro e documentos protegidos em source-dir. Saídas: PPTX/PDF e visão geral em output-dir. font-dir contém arial.ttf/arialbd.ttf usados pelo Pillow; XeLaTeX continua exigindo Arial acessível no ambiente. Sem argumentos, conserva os caminhos anteriores.

## Dependências e integração

Extra presentation instala Pillow; XeLaTeX/TikZ, Arial e pdftoppm devem estar disponíveis externamente. Usa logging_utils e tipos padrão, sem executar programas no import. build_speaker_notes compartilha o modelo e a composição.

Dependências internas detalhadas:

- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `PIL`, `__future__`, `argparse`, `hashlib`, `logging`, `pathlib`, `posixpath`, `re`, `shutil`, `subprocess`, `tcc_phishing.logging_utils`, `tempfile`, `typing`, `xml.etree`, `xml.etree.ElementTree`, `xml.sax.saxutils`, `zipfile`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `Slide (classe)` | Declara os campos comuns de um slide e a lista de elementos OOXML. |
| `slide(section: str, title: str \| None=None) -> Slide` | Cria descrição do slide e a acrescenta a SLIDES. |
| `box(s: Slide, x: float, y: float, w: float, h: float, fill: str=WHITE, border: str \| None=None, radius: float=0) -> None` | Registra caixa/retângulo no modelo visual do slide. |
| `image(s: Slide, x: float, y: float, w: float, h: float) -> None` | Registra posição e dimensões do logo no slide. |
| `line(s: Slide, x1: float, y1: float, x2: float, y2: float, color: str=BLUE, arrow: bool=False, width: float=1.4) -> None` | Registra linha ou seta entre coordenadas do slide. |
| `wrap(value: str, width: float, size: float, bold: bool) -> list[str]` | Quebra texto por largura usando medidas reais da fonte. |
| `text(s: Slide, x: float, y: float, w: float, value: str, size: float=20, color: str=NAVY, bold: bool=False, align: str='left') -> float` | Posiciona e registra texto diagramado no slide. |
| `tag(s: Slide, x: float, y: float, label: str, w: float=190, dark: bool=False) -> None` | Desenha etiqueta visual de seção/conteúdo. |
| `card(s: Slide, x: float, y: float, w: float, h: float, label: str, body: str, dark: bool=False, size: float=20) -> None` | Agrupa caixa, título e corpo em cartão de conteúdo. |
| `content() -> None` | Preenche os 12 slides com o conteúdo fixo da apresentação. |
| `_build_cover_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_motivation_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_proposal_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_foundations_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_related_work_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_architecture_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_dataset_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_preparation_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_evaluation_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_schedule_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_contributions_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `_build_bibliography_slide() -> None` | Monta esta etapa da apresentação preservando conteúdo e coordenadas. |
| `notes_from_markdown() -> None` | Extrai notas de fala do roteiro e as associa aos slides. |
| `emu(n: float) -> str` | Converte coordenadas para unidades OOXML. |
| `fill(color: str) -> str` | Gera XML de preenchimento de forma. |
| `xfrm(e: dict[str, Any]) -> str` | Gera XML de transformação/posição do elemento. |
| `shape_xml(e: dict[str, Any], idx: int) -> str` | Converte elemento visual em forma OOXML. |
| `rels(items: list[tuple[str, str, str]]) -> str` | Gera XML de relações entre partes do arquivo PPTX. |
| `make_pptx(path: Path) -> None` | Escreve pacote PPTX e valida as referências internas. |
| `make_pptx.add(name: str, value: str \| bytes, content_type: str \| None=None) -> None` | Adiciona uma parte ao ZIP do PPTX e registra seu content type. |
| `tex_escape(value: str) -> str` | Escapa caracteres especiais para inserir texto em LaTeX. |
| `make_pdf(path: Path) -> None` | Renderiza slides em LaTeX/PDF e monta prévia PNG. |
| `_compose_slide_latex() -> Path` | Escreve fontes temporárias sem executar programas externos. |
| `_compile_slide_pdf(temp: Path, path: Path) -> None` | Executa as duas passagens exigidas pelo posicionamento TikZ. |
| `_render_overview(temp: Path, path: Path) -> None` | Renderiza a visão geral depois que o PDF está concluído. |
| `build_parser(description: str \| None=__doc__) -> argparse.ArgumentParser` | Declara comandos, opções, valores padrão e handlers CLI. |
| `configure_paths(source_dir: Path, output_dir: Path, font_dir: Path) -> None` | Separa diretórios de entrada/saída e localização de fontes do gerador. |
| `main() -> None` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Parâmetros declarados

Na CLI com subcomandos, consulte `<comando> --help` para identificar a quais comandos cada opção pertence. Valores repetidos na tabela pertencem a parsers distintos.

| Opção/posicional | Definição atual |
|---|---|
| `--source-dir` | `type=Path; default=ROOT / 'anteprojeto'` |
| `--output-dir` | `type=Path; default=ROOT / 'anteprojeto'` |
| `--font-dir` | `type=Path; default=Path('C:/Windows/Fonts')` |

## Falhas, limites e reexecução

Ferramenta ausente, erro LaTeX, relações inválidas, quantidade diferente de 12 ou hashes alterados interrompem. Os outputs são sobrescritos e temporários ficam disponíveis para inspeção. O título/conteúdo são fixos no código; atualizar ciência requer revisão editorial. Não foi regenerada nesta entrega.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pip install -e ".[presentation]"
python scripts/build_presentation.py --help
python scripts/build_presentation.py --source-dir anteprojeto --output-dir .cache/apresentacao --font-dir C:/Windows/Fonts
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
