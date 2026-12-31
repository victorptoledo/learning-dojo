import operator
import re
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from typing import Any

KEY = r"[A-Za-z0-9_.-]+"
QUOTED = r'"(?:[^"\\]|\\.)*"'
PAIR = re.compile(rf'({KEY})(?:=({QUOTED}|[^\s"]*))?(?:\s+|$)')
CONDITION = re.compile(rf'({KEY})(!=|>=|<=|=|>|<|~)({QUOTED}|[^\s"]*)(?:\s+|$)')
NEEDS_QUOTES = re.compile(r'[\s"=\\]')
WORDS = {True: "true", False: "false", None: "null"}
ESCAPES = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}
UNESCAPES = {"n": "\n", "r": "\r", "t": "\t"}
NUMBERS: dict[str, Callable[[float, float], bool]] = {
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}


def write(fields: dict[str, Any]) -> str:
    pairs = []
    for key, value in fields.items():
        if not re.fullmatch(KEY, key):
            raise ValueError(f"bad key {key!r}")
        text = WORDS[value] if value is None or isinstance(value, bool) else str(value)
        if not text or NEEDS_QUOTES.search(text):
            text = '"' + "".join(ESCAPES.get(char, char) for char in text) + '"'
        pairs.append(f"{key}={text}")
    return " ".join(pairs)


def _matches(pattern: re.Pattern[str], text: str) -> Iterator[re.Match[str]]:
    """One match directly behind the other, until the end of the text."""
    text = text.strip()
    at = 0
    while at < len(text):
        match = pattern.match(text, at)
        if match is None:
            raise ValueError(f"cannot read {text[at:]!r}")
        yield match
        at = match.end()


def _value(text: str) -> str:
    if not text.startswith('"'):
        return text
    return re.sub(r"\\(.)", lambda match: UNESCAPES.get(match[1], match[1]), text[1:-1])


def parse(line: str) -> dict[str, str]:
    return {match[1]: "true" if match[2] is None else _value(match[2]) for match in _matches(PAIR, line)}


def _fits(event: dict[str, str], key: str, sign: str, wanted: str) -> bool:
    value = event.get(key)
    if sign == "!=":
        return value != wanted
    if value is None:
        return False
    if sign == "=":
        return value == wanted
    if sign == "~":
        return wanted.casefold() in value.casefold()
    try:
        return NUMBERS[sign](float(value), float(wanted))
    except ValueError:
        return False


def _events(lines: Iterable[str]) -> Iterator[dict[str, str]]:
    for line in lines:
        try:
            event = parse(line)
        except ValueError:
            continue
        if event:
            yield event


def find(lines: Iterable[str], query: str) -> list[dict[str, str]]:
    conditions = [(match[1], match[2], _value(match[3])) for match in _matches(CONDITION, query)]
    return [event for event in _events(lines) if all(_fits(event, *condition) for condition in conditions)]


def count_by(lines: Iterable[str], query: str, key: str) -> dict[str, int]:
    counts = Counter(event[key] for event in find(lines, query) if key in event)
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))
