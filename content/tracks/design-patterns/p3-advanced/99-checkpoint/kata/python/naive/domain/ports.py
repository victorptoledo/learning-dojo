"""The driven ports: what the enrolment use case needs from the world, in its own terms."""

from typing import Protocol, runtime_checkable

from domain.model import Grade, Student


@runtime_checkable
class Students(Protocol):
    """Where students are kept."""

    def find(self, student_id: str) -> Student | None: ...


@runtime_checkable
class Enrolments(Protocol):
    """Who takes which course."""

    def courses_of(self, student_id: str) -> list[str]: ...

    def count_in(self, course: str) -> int: ...

    def add(self, student_id: str, course: str) -> None: ...


@runtime_checkable
class Transcripts(Protocol):
    """A student's grades, in the domain's terms."""

    def of(self, student_id: str) -> list[Grade]: ...


@runtime_checkable
class Notifier(Protocol):
    """Tells a student something."""

    def send(self, student: Student, message: str) -> None: ...
