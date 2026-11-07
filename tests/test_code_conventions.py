"""Impede regressões de legibilidade e ausência de anotações no código próprio."""

from __future__ import annotations

import ast
import io
import json
import tokenize
from pathlib import Path

ROOT: Path = Path(__file__).resolve().parents[1]


def _source_files() -> list[Path]:
    paths: list[Path] = []
    folder: str
    for folder in ("src/tcc_phishing", "scripts", "tests"):
        paths.extend(sorted((ROOT / folder).glob("*.py")))

    paths.append(ROOT / "streamlit_app.py")
    return paths


def _bindings(target: ast.AST) -> list[str]:
    """Elementos de coleções usam o tipo da coleção; imports não são bindings locais."""
    names: list[str] = []
    element: ast.AST
    if isinstance(target, ast.Name):
        names.append(target.id)
    elif isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name):
        if target.value.id == "self":
            names.append(f"self.{target.attr}")
    elif isinstance(target, (ast.Tuple, ast.List)):
        for element in target.elts:
            names.extend(_bindings(element))

    return names


def _scope_nodes(
    scope: ast.Module | ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef,
) -> list[ast.AST]:
    nodes: list[ast.AST] = []
    pending: list[ast.AST] = list(scope.body)
    node: ast.AST
    while pending:
        node = pending.pop()
        nodes.append(node)
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            pending.extend(ast.iter_child_nodes(node))

    return nodes


def test_all_functions_and_bindings_have_annotations() -> None:
    failures: list[str] = []
    path: Path
    node: ast.AST
    argument: ast.arg
    for path in _source_files():
        tree: ast.Module = ast.parse(path.read_text(encoding="utf-8"))
        scopes: list[
            ast.Module | ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef
        ] = [tree]
        attributes: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                scopes.append(node)

            if isinstance(node, ast.AnnAssign):
                attributes.update(_bindings(node.target))

        scope: ast.Module | ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef
        for scope in scopes:
            declared: set[str] = set()
            assigned: set[str] = set()
            nodes: list[ast.AST] = _scope_nodes(scope)
            if isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if scope.returns is None:
                    failures.append(
                        f"{path.name}:{scope.lineno}: retorno de {scope.name}"
                    )

                arguments: list[ast.arg] = (
                    scope.args.posonlyargs + scope.args.args + scope.args.kwonlyargs
                )
                if scope.args.vararg is not None:
                    arguments.append(scope.args.vararg)

                if scope.args.kwarg is not None:
                    arguments.append(scope.args.kwarg)

                for argument in arguments:
                    declared.add(argument.arg)
                    if (
                        argument.arg not in {"self", "cls"}
                        and argument.annotation is None
                    ):
                        failures.append(
                            f"{path.name}:{scope.lineno}: argumento {argument.arg}"
                        )

            for node in nodes:
                if isinstance(node, ast.AnnAssign):
                    declared.update(_bindings(node.target))
                elif isinstance(node, (ast.Global, ast.Nonlocal)):
                    declared.update(node.names)
                elif isinstance(node, ast.Assign):
                    target: ast.expr
                    for target in node.targets:
                        assigned.update(_bindings(target))
                elif isinstance(node, (ast.For, ast.AsyncFor)):
                    assigned.update(_bindings(node.target))
                elif isinstance(node, (ast.With, ast.AsyncWith)):
                    item: ast.withitem
                    for item in node.items:
                        if item.optional_vars is not None:
                            assigned.update(_bindings(item.optional_vars))
                elif isinstance(node, ast.ExceptHandler) and node.name:
                    assigned.add(node.name)

            name: str
            for name in sorted(assigned - declared):
                if name.startswith("self.") and name in attributes:
                    continue

                failures.append(f"{path.relative_to(ROOT)}: variável {name}")

    assert not failures, "\n".join(failures)


def test_control_flow_is_explicit() -> None:
    failures: list[str] = []
    path: Path
    node: ast.AST
    for path in _source_files():
        source: str = path.read_text(encoding="utf-8")
        tree: ast.Module = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(
                node,
                (
                    ast.IfExp,
                    ast.Lambda,
                    ast.ListComp,
                    ast.DictComp,
                    ast.SetComp,
                    ast.GeneratorExp,
                ),
            ):
                failures.append(
                    f"{path.relative_to(ROOT)}:{node.lineno}: {type(node).__name__}"
                )

            if isinstance(
                node,
                (
                    ast.If,
                    ast.For,
                    ast.While,
                    ast.With,
                    ast.Try,
                    ast.FunctionDef,
                    ast.ClassDef,
                ),
            ):
                if node.body and node.body[0].lineno == node.lineno:
                    failures.append(f"{path.name}:{node.lineno}: corpo compactado")

        token: tokenize.TokenInfo
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type == tokenize.OP and token.string == ";":
                failures.append(
                    f"{path.name}:{token.start[0]}: instruções com ponto e vírgula"
                )

    assert not failures, "\n".join(failures)


def test_notebook_python_cells_are_readable_and_have_no_outputs() -> None:
    # Magics são comandos do ambiente Colab; somente trechos Python são analisados.
    notebook: dict = json.loads(
        (ROOT / "notebooks/colab_setup.ipynb").read_text(encoding="utf-8")
    )
    cell: dict
    line: str
    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue

        assert not cell.get("outputs")
        python_lines: list[str] = []
        for line in cell["source"]:
            if not line.lstrip().startswith(("!", "%")):
                python_lines.append(line)

        tree: ast.Module = ast.parse("".join(python_lines))
        node: ast.AST
        for node in ast.walk(tree):
            assert not isinstance(
                node,
                (
                    ast.IfExp,
                    ast.Lambda,
                    ast.ListComp,
                    ast.DictComp,
                    ast.SetComp,
                    ast.GeneratorExp,
                ),
            )
