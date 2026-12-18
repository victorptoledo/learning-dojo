"""Reports (the abstraction) write through any Format (the implementation): a Bridge."""

from abc import ABC, abstractmethod
from typing import Protocol

from fmt import format_number
from ranges import Range
from sheet import Sheet


class Format(Protocol):
    def table(self, header: list[str], rows: list[list[str]]) -> str: ...


class CsvFormat:
    def table(self, header: list[str], rows: list[list[str]]) -> str:
        return "".join(self._line(cells) for cells in [header, *rows])

    @staticmethod
    def _line(cells: list[str]) -> str:
        def quote(cell: str) -> str:
            if any(c in cell for c in ',"\n'):
                return '"' + cell.replace('"', '""') + '"'
            return cell

        return ",".join(quote(cell) for cell in cells) + "\n"


class MarkdownFormat:
    def table(self, header: list[str], rows: list[list[str]]) -> str:
        lines = [header, ["---"] * len(header), *rows]
        return "".join(
            "|" + "".join(f" {c.replace('|', '\\|')} |" for c in cells) + "\n"
            for cells in lines
        )


class Report(ABC):
    def __init__(self, format: Format) -> None:
        self._format = format

    def render(self, sheet: Sheet, cells: Range) -> str:
        header = ["#"]
        rows: list[list[str]] = []
        current = ""
        for name in cells:
            number = name[1:]
            if number != current:
                current = number
                rows.append([number])
            if len(rows) == 1:
                header.append(name[0])
            rows[-1].append(self._cell(sheet, name))
        return self._format.table(header, rows)

    @abstractmethod
    def _cell(self, sheet: Sheet, name: str) -> str: ...


class ValuesReport(Report):
    def _cell(self, sheet: Sheet, name: str) -> str:
        return format_number(sheet.value(name))


class FormulasReport(Report):
    def _cell(self, sheet: Sheet, name: str) -> str:
        return sheet.input(name)
