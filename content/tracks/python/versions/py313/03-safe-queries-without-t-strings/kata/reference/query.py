"""SQL from format templates for Python 3.13, where template strings do not exist yet."""

import re
from string import Formatter

IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def build_query(template: str, /, **values: object) -> tuple[str, tuple[object, ...]]:
    """The SQL text with ? placeholders, and the parameters in order."""
    parts: list[str] = []
    params: list[object] = []
    for literal, name, spec, conversion in Formatter().parse(template):
        parts.append(literal)
        if name is None:
            continue
        if conversion is not None or not name.isidentifier():
            raise ValueError(f"unsupported field {{{name}}} in the template")
        value = values[name]
        if spec == "ident":
            if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
                raise ValueError(f"not a safe identifier: {value!r}")
            parts.append(f'"{value}"')
        elif spec:
            raise ValueError(f"unsupported format spec {spec!r}")
        elif isinstance(value, (list, tuple)):
            if not value:
                raise ValueError(f"{name} is empty")
            parts.append(", ".join("?" * len(value)))
            params.extend(value)
        else:
            parts.append("?")
            params.append(value)
    return "".join(parts), tuple(params)
