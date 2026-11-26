"""In-memory repositories behind the Students and Enrolments ports."""

from domain.model import Student


class InMemoryStudents:
    def __init__(self) -> None:
        self._by_id: dict[str, Student] = {}

    def add(self, student: Student) -> None:
        if student.student_id in self._by_id:
            raise ValueError(f"student already exists: {student.student_id}")
        self._by_id[student.student_id] = student

    def find(self, student_id: str) -> Student | None:
        return self._by_id.get(student_id)


class InMemoryEnrolments:
    def __init__(self) -> None:
        self._by_student: dict[str, list[str]] = {}

    def courses_of(self, student_id: str) -> list[str]:
        return list(self._by_student.get(student_id, []))

    def count_in(self, course: str) -> int:
        return sum(1 for courses in self._by_student.values() if course in courses)

    def add(self, student_id: str, course: str) -> None:
        self._by_student.setdefault(student_id, []).append(course)
