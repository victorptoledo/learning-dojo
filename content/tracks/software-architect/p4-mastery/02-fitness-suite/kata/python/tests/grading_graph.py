"""Reads the source files of a package, and the modules each one imports.

It plays the part import-linter plays in a real project: it parses every file with `ast`, so an
import at the top, inside a function or under `if TYPE_CHECKING` counts, and a comment does not.
One thing it cannot see, like every import checker: a module loaded by name at run time.

Every use of the console, the system clock or the environment (`print`, `date.today()`,
`datetime.now()`, `time`, `os`, `sys`) shows up as one extra name: `ambient`.

The grading tests use this copy, whatever happens to the one in `fitness`.
"""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AMBIENT = "ambient"


def scan(root: str) -> dict[str, set[str]]:
    """Every module under the package `root`, mapped to the modules it imports, itself excluded.

    Modules of the standard library and of other packages are included as targets.
    """
    return {name: _uses(name, path) for name, path in _modules(root).items()}


def abstract_modules(root: str) -> set[str]:
    """The modules under `root` that define only interfaces: classes based on Protocol or ABC."""
    found = set()
    for name, path in _modules(root).items():
        classes = [
            node for node in ast.parse(path.read_text()).body if isinstance(node, ast.ClassDef)
        ]
        if classes and all(_is_abstract(node) for node in classes):
            found.add(name)
    return found


def package_of(module: str) -> str:
    """The package of a module: `shop.domain` for `shop.domain.order`."""
    return module.rpartition(".")[0]


def package_dependencies(graph: dict[str, set[str]]) -> dict[str, set[str]]:
    """Every scanned package, mapped to the other scanned packages its modules import."""
    packages: dict[str, set[str]] = {package_of(module): set() for module in graph}
    for module, uses in graph.items():
        here = package_of(module)
        packages[here] |= {package_of(used) for used in uses if used in graph} - {here}
    return packages


def _modules(root: str) -> dict[str, Path]:
    """Module name to file. An empty `__init__.py` is not a module worth listing."""
    found = {}
    for path in sorted(ROOT.joinpath(*root.split(".")).rglob("*.py")):
        parts = path.relative_to(ROOT).with_suffix("").parts
        if parts[-1] == "__init__":
            if not path.read_text().strip():
                continue
            parts = parts[:-1]
        found[".".join(parts)] = path
    return found


def _uses(module: str, path: Path) -> set[str]:
    package = module if path.name == "__init__.py" else package_of(module)
    uses: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            uses |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parts = package.split(".")
                base = ".".join(parts[: len(parts) - node.level + 1] + ([base] if base else []))
            for alias in node.names:
                uses.add(f"{base}.{alias.name}" if _is_module(f"{base}.{alias.name}") else base)
        elif _reads_clock_or_console(node):
            uses.add(AMBIENT)
    if uses & {"os", "sys", "time"}:
        uses.add(AMBIENT)
    return uses - {module}


def _is_module(name: str) -> bool:
    path = ROOT.joinpath(*name.split("."))
    return path.with_suffix(".py").is_file() or path.is_dir()


def _reads_clock_or_console(node: ast.AST) -> bool:
    if isinstance(node, ast.Name):
        return node.id in {"print", "input"}
    if not isinstance(node, ast.Attribute) or node.attr not in {"today", "now", "utcnow"}:
        return False
    owner = (
        node.value.attr if isinstance(node.value, ast.Attribute) else getattr(node.value, "id", "")
    )
    return owner in {"date", "datetime"}


def _is_abstract(node: ast.ClassDef) -> bool:
    names = {
        base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", "")
        for base in node.bases
    }
    return bool(names & {"Protocol", "ABC"})
