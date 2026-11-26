"""Works, but keeps the credit rule inline instead of running every requirement."""

from domain import rules
from domain.model import Applicant, Course
from domain.ports import Enrolments, Notifier, Students, Transcripts


class EnrolmentService:
    def __init__(self, students: Students, enrolments: Enrolments, transcripts: Transcripts, notifier: Notifier) -> None:
        self._students = students
        self._enrolments = enrolments
        self._transcripts = transcripts
        self._notifier = notifier

    def enrol(self, student_id: str, course: Course) -> str:
        student = self._students.find(student_id)
        if student is None:
            raise ValueError(f"unknown student: {student_id}")
        if student.credits < course.min_credits:
            return f"refused: needs {course.min_credits} credits"
        applicant = Applicant(
            student, tuple(self._transcripts.of(student_id)), tuple(self._enrolments.courses_of(student_id))
        )
        for requirement in rules.for_course(course):
            if not requirement.rule.is_satisfied_by(applicant):
                return f"refused: {requirement.reason}"
        if self._enrolments.count_in(course.code) >= course.capacity:
            return "refused: course full"
        self._enrolments.add(student_id, course.code)
        self._notifier.send(student, f"enrolled in {course.code}")
        return "enrolled"
