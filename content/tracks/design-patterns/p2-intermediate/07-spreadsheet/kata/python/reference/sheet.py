"""The sheet is the mediator between cells and the originator of snapshots (Memento)."""

import re
from types import MappingProxyType

from cell import Cell
from formula import Num, parse
from style import Style, Styles

_NAME = re.compile(r"[A-Z][1-9][0-9]?")
_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")


class Snapshot:
    """An opaque memento: only the Sheet that made it reads it."""

    __slots__ = ("_inputs", "_styles")

    def __init__(self, inputs: dict[str, str], styles: dict[str, Style]) -> None:
        self._inputs = MappingProxyType(dict(inputs))
        self._styles = MappingProxyType(dict(styles))


class Sheet:
    def __init__(self) -> None:
        self._cells: dict[str, Cell] = {}
        self._styles = Styles()
        self._styled: dict[str, Style] = {}

    def set(self, name: str, text: str) -> list[str]:
        """Sets a cell to a number, a formula starting with '=', or "" to clear it.

        Returns the cells whose value changed, each after the cells it depends on."""
        _check_name(name)
        cell = _parse_cell(text)
        previous = self._cells.get(name)
        old_value = self.value(name)
        self._put(name, cell)
        if cell is not None and self._reaches(name, name, set()):
            self._put(name, previous)
            raise ValueError(f"the formula of {name} would refer to itself")
        order = self._affected(name)
        before = {
            each: old_value if each == name else self.value(each) for each in order
        }
        for each in order:
            self._recompute(each)
        return [each for each in order if before[each] != self.value(each)]

    def value(self, name: str) -> float:
        cell = self._cells.get(name)
        return cell.value if cell else 0.0

    def input(self, name: str) -> str:
        cell = self._cells.get(name)
        return cell.text if cell else ""

    def save(self) -> Snapshot:
        return Snapshot(
            {name: cell.text for name, cell in self._cells.items()}, self._styled
        )

    def restore(self, snapshot: Snapshot) -> None:
        self._cells = {}
        for name, text in snapshot._inputs.items():
            cell = _parse_cell(text)
            assert cell is not None
            self._cells[name] = cell
        self._styled = dict(snapshot._styles)
        done: set[str] = set()
        for name in list(self._cells):
            self._evaluate(name, done)

    def style(self, name: str, bold: bool, color: str) -> None:
        _check_name(name)
        self._styled[name] = self._styles.of(bold, color)

    def style_of(self, name: str) -> Style:
        return self._styled.get(name, self._styles.plain())

    def distinct_styles(self) -> int:
        return self._styles.count()

    def _put(self, name: str, cell: Cell | None) -> None:
        if cell is None:
            self._cells.pop(name, None)
        else:
            self._cells[name] = cell

    def _reaches(self, start: str, target: str, seen: set[str]) -> bool:
        cell = self._cells.get(start)
        if cell is None:
            return False
        for ref in cell.formula.refs():
            if ref == target:
                return True
            if ref not in seen:
                seen.add(ref)
                if self._reaches(ref, target, seen):
                    return True
        return False

    def _affected(self, start: str) -> list[str]:
        dirty: set[str] = set()
        self._collect(start, dirty)
        order: dict[str, None] = {}
        for name in dirty:
            self._visit(name, dirty, order)
        return list(order)

    def _collect(self, name: str, dirty: set[str]) -> None:
        if name in dirty:
            return
        dirty.add(name)
        for other, cell in list(self._cells.items()):
            if name in cell.formula.refs():
                self._collect(other, dirty)

    def _visit(self, name: str, dirty: set[str], order: dict[str, None]) -> None:
        if name in order:
            return
        cell = self._cells.get(name)
        if cell is not None:
            for ref in cell.formula.refs():
                if ref in dirty:
                    self._visit(ref, dirty, order)
        order[name] = None

    def _recompute(self, name: str) -> None:
        cell = self._cells.get(name)
        if cell is not None:
            cell.value = cell.formula.eval(self.value)

    def _evaluate(self, name: str, done: set[str]) -> None:
        if name in done:
            return
        done.add(name)
        cell = self._cells.get(name)
        if cell is None:
            return
        for ref in cell.formula.refs():
            self._evaluate(ref, done)
        self._recompute(name)


def _check_name(name: str) -> None:
    if not _NAME.fullmatch(name):
        raise ValueError(f"not a cell name: {name}")


def _parse_cell(text: str) -> Cell | None:
    if text == "":
        return None
    if text.startswith("="):
        return Cell(text, parse(text[1:]))
    if _NUMBER.fullmatch(text):
        return Cell(text, Num(float(text)))
    raise ValueError(f"a cell holds a number or a formula starting with '=': {text}")
