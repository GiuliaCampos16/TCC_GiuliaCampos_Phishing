# tests/test_code_conventions.py

Verifica automaticamente tipagem explícita e fluxo de controle legível.

[Código/arquivo original](../../tests/test_code_conventions.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Percorre fontes por AST; verifica assinaturas e declarações de variáveis, incluindo for/with/except e atributos. Rejeita condicionais inline, lambdas e comprehensions/geradores compactados no código próprio. Verifica células Python do notebook sem executar magics e exige outputs limpos.

## Entradas e saídas

Entrada: código próprio e notebook. Saída: asserts com arquivo e identificação da regressão. Não altera arquivos.

## Dependências e integração

pytest, ast, json e pathlib. Complementa mypy: o verificador de tipos não exige por si só anotações em todas as variáveis locais.

Imports encontrados (incluindo opcionais/locais): `__future__`, `ast`, `io`, `json`, `pathlib`, `tokenize`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `_source_files() -> list[Path]` | Enumera os arquivos Python sujeitos às convenções do projeto. |
| `_bindings(target: ast.AST) -> list[str]` | Elementos de coleções usam o tipo da coleção; imports não são bindings locais. |
| `_scope_nodes(scope: ast.Module \| ast.FunctionDef \| ast.AsyncFunctionDef \| ast.ClassDef) -> list[ast.AST]` | Percorre um escopo sem misturar bindings de funções ou classes internas. |
| `test_all_functions_and_bindings_have_annotations() -> None` | Exige anotações nas funções e nos bindings próprios. |
| `test_control_flow_is_explicit() -> None` | Rejeita lógica compactada e instruções agrupadas com ponto e vírgula. |
| `test_notebook_python_cells_are_readable_and_have_no_outputs() -> None` | Confere células Python explícitas e outputs limpos sem executar o notebook. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falhas indicam anotações ausentes ou lógica compactada. Imports não são variáveis locais; elementos de coleções usam o tipo da coleção; atributos podem ser declarados no inicializador.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_code_conventions.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
