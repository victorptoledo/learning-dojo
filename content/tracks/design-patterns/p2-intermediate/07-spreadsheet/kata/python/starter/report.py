from typing import Protocol

from ranges import Range
from sheet import Sheet


class Format(Protocol):
    def table(self, header: list[str], rows: list[list[str]]) -> str: ...


class CsvFormat:
    def table(self, header: list[str], rows: list[list[str]]) -> str:
        raise NotImplementedError


class MarkdownFormat:
    def table(self, header: list[str], rows: list[list[str]]) -> str:
        raise NotImplementedError


class ValuesReport:
    def __init__(self, format: Format) -> None:
        raise NotImplementedError

    def render(self, sheet: Sheet, cells: Range) -> str:
        raise NotImplementedError


class FormulasReport:
    def __init__(self, format: Format) -> None:
        raise NotImplementedError

    def render(self, sheet: Sheet, cells: Range) -> str:
        raise NotImplementedError
