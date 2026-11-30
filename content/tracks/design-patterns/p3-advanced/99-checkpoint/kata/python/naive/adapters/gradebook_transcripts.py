"""Anti-corruption layer: turns the gradebook's strings into grades, skipping what is broken."""

from domain.model import Grade
from legacy.gradebook import LegacyGradebook

_BASE = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}


class GradebookTranscripts:
    def __init__(self, gradebook: LegacyGradebook) -> None:
        self._gradebook = gradebook

    def of(self, student_id: str) -> list[Grade]:
        grades = []
        for entry in self._gradebook.transcript(student_id).split(";"):
            parts = entry.split(":")
            if len(parts) != 2 or not parts[0].strip():
                continue
            points = _points(parts[1].strip())
            if points is not None:
                grades.append(Grade(parts[0].strip(), points))
        return grades


def _points(letter: str) -> float | None:
    """A to F, with an optional + or - worth 0.3; A+ stays 4.0 and F is always 0.0."""
    if not 1 <= len(letter) <= 2 or letter[0] not in _BASE:
        return None
    base = _BASE[letter[0]]
    if len(letter) == 1:
        return base
    if letter[1] not in "+-":
        return None
    if base == 0.0:
        return 0.0
    return min(4.0, base + 0.3) if letter[1] == "+" else base - 0.3
