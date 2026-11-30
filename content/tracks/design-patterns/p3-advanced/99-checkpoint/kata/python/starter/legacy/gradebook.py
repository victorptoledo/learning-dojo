"""The registrar's gradebook library, from 2006. Do not change it: other systems use it.

A transcript is one string such as "MATH101:B+;PHYS201:C", or "" when the student has no
grades. Old rows may hold empty or broken entries.
"""


class LegacyGradebook:
    def __init__(self) -> None:
        self._rows: dict[str, str] = {}

    def put(self, student_id: str, transcript: str) -> None:
        self._rows[student_id] = transcript

    def transcript(self, student_id: str) -> str:
        return self._rows.get(student_id, "")
