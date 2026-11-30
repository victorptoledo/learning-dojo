"""Prompt templates kept in files: a header, sections, partials, a library and a budget."""

import html
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

ROLES = ("system", "user", "assistant")
HEADER_KEYS = ("name", "version", "variables")
NAME = re.compile(r"[a-z][a-z0-9-]*")
VARIABLE = re.compile(r"[a-z_][a-z0-9_]*")
PLACEHOLDER = re.compile(r"\{\{\s*([a-z_][a-z0-9_]*)\s*(?:\|\s*([a-z]+)\s*)?\}\}")
PARTIAL = re.compile(r"\{\{>\s*([a-z][a-z0-9-]*)\s*\}\}")
FILTERS = ("xml",)


class TemplateError(Exception):
    """Every problem found, in `.problems`."""

    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def count_tokens(text: str) -> int:
    return math.ceil(len(text) / 4)


@dataclass
class Fitted:
    messages: list[dict]
    tokens: int
    dropped: dict[str, int] = field(default_factory=dict)


@dataclass
class Template:
    name: str
    version: int
    variables: dict[str, str | None]
    lists: tuple[str, ...]
    sections: list[tuple[str, str]]

    def _check(self, values: dict) -> None:
        problems = [f"missing variable '{v}'" for v, d in self.variables.items() if d is None and v not in values]
        problems += [f"unexpected variable '{v}'" for v in sorted(values) if v not in self.variables]
        for variable, value in values.items():
            if variable in self.lists:
                if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
                    problems.append(f"variable '{variable}' must be a list of strings")
            elif variable in self.variables and not isinstance(value, str):
                problems.append(f"variable '{variable}' must be a string")
        if problems:
            raise TemplateError(problems)

    def _messages(self, values: dict) -> list[dict]:
        def fill(match: re.Match) -> str:
            variable, filter_name = match.group(1), match.group(2)
            value = values.get(variable, self.variables[variable])
            items = value if variable in self.lists else [value]
            if filter_name == "xml":
                items = [html.escape(item, quote=False) for item in items]
            return "\n\n".join(items)

        return [{"role": role, "content": PLACEHOLDER.sub(fill, text)} for role, text in self.sections]

    def render(self, values: dict) -> list[dict]:
        self._check(values)
        return self._messages(values)

    def fit(self, values: dict, budget: int) -> Fitted:
        self._check(values)
        current = {name: list(value) if name in self.lists else value for name, value in values.items()}
        for name in self.lists:
            current.setdefault(name, [])
        dropped = {name: 0 for name in self.lists}
        while True:
            messages = self._messages(current)
            tokens = sum(count_tokens(message["content"]) for message in messages)
            if tokens <= budget:
                return Fitted(messages, tokens, {k: v for k, v in dropped.items() if v})
            trimmable = [name for name in reversed(self.lists) if current[name]]
            if not trimmable:
                raise TemplateError([f"needs {tokens} tokens, budget is {budget}"])
            current[trimmable[0]].pop()
            dropped[trimmable[0]] += 1


def expand_partials(text: str, folder: Path, chain: tuple[str, ...], problems: list[str]) -> str:
    def include(match: re.Match) -> str:
        name = match.group(1)
        if name in chain:
            problems.append("partial cycle: " + " -> ".join((*chain, name)))
            return ""
        path = folder / f"{name}.md"
        if not path.is_file():
            problems.append(f"no partial '{name}'")
            return ""
        return expand_partials(path.read_text(encoding="utf-8").strip(), folder, (*chain, name), problems)

    return PARTIAL.sub(include, text)


def parse_header(lines: list[str], problems: list[str]) -> tuple[dict[str, str], int]:
    if not lines or lines[0].strip() != "---":
        problems.append("the file must start with a --- header")
        return {}, 0
    header: dict[str, str] = {}
    for index in range(1, len(lines)):
        line = lines[index]
        if line.strip() == "---":
            return header, index + 1
        key, _, value = line.partition(":")
        key = key.strip()
        if key not in HEADER_KEYS:
            problems.append(f"unknown header key '{key}'")
        else:
            header[key] = value.strip()
    problems.append("the header has no closing ---")
    return header, len(lines)


def load(path: str | Path) -> Template:
    path = Path(path)
    if not path.is_file():
        raise TemplateError([f"no such file: {path}"])
    lines = path.read_text(encoding="utf-8").splitlines()
    problems: list[str] = []
    header, body_start = parse_header(lines, problems)

    name = header.get("name", "")
    if not NAME.fullmatch(name):
        problems.append("the header needs a name (lowercase letters, digits and -)")
    version_text = header.get("version", "")
    version = int(version_text) if version_text.isdigit() and int(version_text) > 0 else 0
    if not version:
        problems.append("the header needs a version (a whole number from 1)")

    variables: dict[str, str | None] = {}
    lists: list[str] = []
    for item in filter(None, (part.strip() for part in header.get("variables", "").split(","))):
        variable, has_default, default = (part.strip() for part in item.partition("="))
        if variable.endswith("[]"):
            variable = variable[:-2]
            lists.append(variable)
            has_default, default = "=", ""
        if not VARIABLE.fullmatch(variable):
            problems.append(f"bad variable name '{variable}'")
            continue
        variables[variable] = default if has_default else None

    sections: list[tuple[str, list[str]]] = []
    for line in lines[body_start:]:
        if line.startswith("## "):
            role = line[3:].strip()
            if role not in ROLES:
                problems.append(f"unknown section '{role}'")
            elif role == "system" and sections:
                problems.append("system must be the first section")
            sections.append((role, []))
        elif sections:
            sections[-1][1].append(line)
        elif line.strip():
            problems.append("text before the first section")
            sections.append(("", []))
    if not any(role == "user" for role, _ in sections):
        problems.append("no user section")

    built = []
    for role, body in sections:
        if role in ROLES:
            text = expand_partials("\n".join(body).strip(), path.parent / "partials", (), problems)
            built.append((role, text))

    used: list[str] = []
    for _, text in built:
        for match in PLACEHOLDER.finditer(text):
            if match.group(2) and match.group(2) not in FILTERS:
                problems.append(f"unknown filter '{match.group(2)}'")
            if match.group(1) not in used:
                used.append(match.group(1))
    problems += [f"undeclared variable '{v}'" for v in used if v not in variables]
    problems += [f"unused variable '{v}'" for v in variables if v not in used]
    if problems:
        raise TemplateError(problems)
    return Template(name, version, variables, tuple(lists), built)


class Library:
    """Every `*.prompt` file of a folder, by name and version."""

    def __init__(self, folder: str | Path):
        self.templates: dict[tuple[str, int], Template] = {}
        problems: list[str] = []
        for path in sorted(Path(folder).glob("*.prompt")):
            try:
                template = load(path)
            except TemplateError as error:
                problems += [f"{path.name}: {problem}" for problem in error.problems]
                continue
            key = (template.name, template.version)
            if key in self.templates:
                problems.append(f"{path.name}: duplicate prompt '{template.name}' version {template.version}")
            else:
                self.templates[key] = template
        if problems:
            raise TemplateError(problems)

    def names(self) -> list[str]:
        return sorted({name for name, _ in self.templates})

    def get(self, name: str, version: int | None = None) -> Template:
        versions = sorted(v for n, v in self.templates if n == name)
        if not versions:
            raise TemplateError([f"no prompt '{name}'"])
        if version is None:
            return self.templates[(name, versions[-1])]
        if version not in versions:
            raise TemplateError([f"no prompt '{name}' version {version}"])
        return self.templates[(name, version)]
