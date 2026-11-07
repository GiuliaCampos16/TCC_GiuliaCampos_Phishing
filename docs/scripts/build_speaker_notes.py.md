# scripts/build_speaker_notes.py

Cria PDF de ensaio com miniatura e fala de cada slide.

[Código/arquivo original](../../scripts/build_speaker_notes.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Importa o gerador de slides sem executar seu main; content reconstrói as descrições. Lê o roteiro Markdown, exige 12 seções com fala/tempo, copia o PDF dos slides para pasta temporária e gera LaTeX com cada miniatura e anotação. Compila com XeLaTeX e copia o resultado final.

## Entradas e saídas

Sem argumentos. Entradas: anteprojeto/ROTEIRO_APRESENTACAO.md e APRESENTACAO_ANTEPROJETO.pdf. Saída: FALAS_APRESENTACAO.pdf; caminho do PDF e temporário no stdout; resumo no log.

## Dependências e integração

build_presentation (OUT, SLIDES, content e tex_escape), Pillow importado transitivamente, XeLaTeX com Arial e logging_utils. Use python scripts/build_speaker_notes.py: o import irmão depende desse modo de execução.

Dependências internas detalhadas:

- [scripts/build_presentation.py](build_presentation.py.md)
- [src/tcc_phishing/logging_utils.py](../src/tcc_phishing/logging_utils.py.md)

Imports encontrados (incluindo opcionais/locais): `build_presentation`, `logging`, `pathlib`, `re`, `shutil`, `subprocess`, `tcc_phishing.logging_utils`, `tempfile`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `main()` | Coordena a execução deste entrypoint conforme o workflow descrito acima. |

As assinaturas refletem o código atual. A tipagem completa dos módulos antigos será feita nas etapas registradas no TODO.

## Falhas, limites e reexecução

Falha se seções/falas/tempos faltarem, se XeLaTeX falhar ou se detectar Overfull/Missing character. Sobrescreve PDF de falas, não os slides/roteiro. O PDF de slides deve estar coerente com o conteúdo atual. Não foi executado nesta entrega.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python scripts/build_speaker_notes.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
