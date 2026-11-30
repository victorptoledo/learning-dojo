"""The enrolment model: plain values the rules look at."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Student:
    student_id: str
    name: str
    credits: int


@dataclass(frozen=True)
class Course:
    """A course offering; `prerequisite` is a course code, or None when there is none."""

    code: str
    capacity: int
    min_credits: int
    prerequisite: str | None = None

    def __post_init__(self) -> None:
        if not self.code or not self.code.strip():
            raise ValueError("course code is required")
        if self.capacity < 1:
            raise ValueError("capacity must be at least 1")
        if self.min_credits < 0:
            raise ValueError("credits cannot be negative")


@dataclass(frozen=True)
class Grade:
    """One line of a transcript, in grade points: A is 4.0, F is 0.0."""

    course: str
    points: float


@dataclass(frozen=True)
class Applicant:
    """What the enrolment rules look at: the student, their grades and their current courses."""

    student: Student
    transcript: tuple[Grade, ...]
    enrolments: tuple[str, ...]
