# scripts/build_speaker_notes.py

Cria PDF de ensaio com miniatura e fala de cada slide.

[Código/arquivo original](../../scripts/build_speaker_notes.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Mantém imports como pacote e execução direta. Recebe caminhos pelo parser compartilhado, configura o gerador, reconstrói descrições e lê roteiro/PDF em source-dir. Monta LaTeX de miniaturas/falas, compila e grava FALAS_APRESENTACAO.pdf em output-dir. O destino existente gera WARNING.

## Entradas e saídas

--source-dir, --output-dir e --font-dir têm os mesmos defaults da apresentação. source-dir precisa conter ROTEIRO_APRESENTACAO.md e APRESENTACAO_ANTEPROJETO.pdf. Saída: FALAS_APRESENTACAO.pdf em output-dir, com fontes/logs de compilação no temporário.

## Dependências e integração

build_presentation (OUT, SLIDES, content e tex_escape), Pillow importado transitivamente, XeLaTeX com Arial e logging_utils. Use python scripts/build_speaker_notes.py: o import irmão depende desse modo de execução.

Dependências internas detalhadas:

- [scripts/__init__.py](__init__.py.md)
- [scripts/build_presentation.py](build_presentation.py.md)
- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `argparse`, `importlib`, `logging`, `pathlib`, `re`, `scripts`, `shutil`, `subprocess`, `tcc_phishing.logging_utils`, `tempfile`, `typing`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `main() -> None` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha se seções/falas/tempos faltarem, se XeLaTeX falhar ou se detectar Overfull/Missing character. Sobrescreve PDF de falas, não os slides/roteiro. O PDF de slides deve estar coerente com o conteúdo atual. Não foi executado nesta entrega.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python scripts/build_speaker_notes.py --help
python scripts/build_speaker_notes.py --source-dir anteprojeto --output-dir .cache/falas
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
