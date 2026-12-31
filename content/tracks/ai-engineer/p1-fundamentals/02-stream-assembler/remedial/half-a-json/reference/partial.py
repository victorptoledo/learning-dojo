import json
import re
from typing import Any

SPACE = re.compile(r"[ \t\n\r]*")
SCALAR = re.compile(r"[-+.0-9a-zA-Z]+")
ESCAPE = re.compile(r'\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4})')
HALF_ESCAPE = re.compile(r"\\(?:u[0-9a-fA-F]{0,3})?")
WORDS = ("true", "false", "null")
HALF_NUMBER = re.compile(r"-?(?:(?:0|[1-9][0-9]*)(?:\.[0-9]*)?(?:[eE][-+]?[0-9]*)?)?")


class _End(Exception):
    """The text ends in the middle. The value is what is known, or nothing."""

    def __init__(self, *value: Any) -> None:
        self.value = value


class _Reader:
    def __init__(self, text: str) -> None:
        self.text = text
        self.at = 0

    def peek(self) -> str:
        """The next character after the spaces."""
        match = SPACE.match(self.text, self.at)
        assert match
        self.at = match.end()
        if self.at == len(self.text):
            raise _End
        return self.text[self.at]

    def take(self, wanted: str) -> str:
        char = self.peek()
        if char not in wanted:
            raise ValueError(f"expected one of {wanted!r} at {self.at}, got {char!r}")
        self.at += 1
        return char

    def value(self) -> Any:
        match self.peek():
            case "{":
                return self.object()
            case "[":
                return self.list()
            case '"':
                return self.string()
            case _:
                return self.scalar()

    def object(self) -> dict[str, Any]:
        result: dict[str, Any] = {}
        try:
            self.take("{")
            if self.peek() == "}":
                self.at += 1
                return result
            while True:
                if self.peek() != '"':
                    raise ValueError(f"expected a key at {self.at}")
                try:
                    key = self.string()
                    self.take(":")
                    self.peek()
                except _End:
                    raise _End from None
                try:
                    result[key] = self.value()
                except _End as end:
                    if end.value:
                        result[key] = end.value[0]
                    raise
                if self.take(",}") == "}":
                    return result
        except _End:
            raise _End(result) from None

    def list(self) -> list[Any]:
        result: list[Any] = []
        try:
            self.take("[")
            if self.peek() == "]":
                self.at += 1
                return result
            while True:
                try:
                    result.append(self.value())
                except _End as end:
                    result.extend(end.value)
                    raise
                if self.take(",]") == "]":
                    return result
        except _End:
            raise _End(result) from None

    def string(self) -> str:
        start = self.at
        self.at += 1
        while self.at < len(self.text):
            char = self.text[self.at]
            if char == '"':
                self.at += 1
                return json.loads(self.text[start : self.at])
            if char == "\\":
                escape = ESCAPE.match(self.text, self.at)
                if not escape:
                    if HALF_ESCAPE.fullmatch(self.text, self.at):
                        break
                    raise ValueError(f"bad escape at {self.at}")
                self.at = escape.end()
            else:
                self.at += 1
        known = json.loads(self.text[start : self.at] + '"')
        if known and "\ud800" <= known[-1] <= "\udbff":
            known = known[:-1]
        self.at = len(self.text)
        raise _End(known)

    def scalar(self) -> Any:
        match = SCALAR.match(self.text, self.at)
        if not match:
            raise ValueError(f"unexpected {self.text[self.at]!r} at {self.at}")
        word = match.group()
        if match.end() == len(self.text):
            if word in WORDS:
                self.at = match.end()
                return json.loads(word)
            if any(full.startswith(word) for full in WORDS) or HALF_NUMBER.fullmatch(word):
                raise _End
        self.at = match.end()
        return json.loads(word)


def read(text: str) -> Any:
    """The value of a JSON text that may not be complete yet."""
    reader = _Reader(text)
    try:
        value = reader.value()
    except _End as end:
        return end.value[0] if end.value else None
    try:
        reader.peek()
    except _End:
        return value
    raise ValueError(f"something is left at {reader.at}")
