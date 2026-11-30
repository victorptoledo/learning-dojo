"""These tests describe the design you are refactoring towards, so they fail to import until the
ports and adapters exist (see README.md). Start with the model and the ports."""

from adapters.in_memory import InMemoryEnrolments, InMemoryStudents
from app import enrolment_service
from domain.model import Course, Student
from legacy.gradebook import LegacyGradebook


def test_a_student_with_the_credits_and_the_prerequisite_is_enrolled():
    students, enrolments, gradebook = InMemoryStudents(), InMemoryEnrolments(), LegacyGradebook()
    service = enrolment_service(students, enrolments, gradebook)
    students.add(Student("s1", "Ana", 30))
    gradebook.put("s1", "MATH101:B+")

    assert service.enrol("s1", Course("MATH201", 30, 20, "MATH101")) == "enrolled"
    assert enrolments.courses_of("s1") == ["MATH201"]


def test_a_failed_prerequisite_is_refused():
    students, enrolments, gradebook = InMemoryStudents(), InMemoryEnrolments(), LegacyGradebook()
    service = enrolment_service(students, enrolments, gradebook)
    students.add(Student("s2", "Bo", 30))
    gradebook.put("s2", "MATH101:F")

    assert service.enrol("s2", Course("MATH201", 30, 20, "MATH101")) == "refused: needs MATH101"
