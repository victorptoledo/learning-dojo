"""Enrols students in courses. Everything lives here: the students, the enrolments, the
gradebook and the mail, all module-level, so nothing can be replaced in a test."""

from legacy.gradebook import LegacyGradebook

# student id -> (name, credits)
STUDENTS: dict[str, tuple[str, int]] = {}
# student id -> course codes
ENROLMENTS: dict[str, list[str]] = {}
GRADEBOOK = LegacyGradebook()


class EnrolmentService:
    def enrol(self, student_id: str, course: str, capacity: int, min_credits: int, prerequisite: str | None) -> str:
        student = STUDENTS.get(student_id)
        if student is None:
            raise ValueError(f"unknown student: {student_id}")
        name, credits = student
        if credits < min_credits:
            return f"refused: needs {min_credits} credits"
        if prerequisite is not None:
            passed = False
            for entry in GRADEBOOK.transcript(student_id).split(";"):
                parts = entry.split(":")
                if len(parts) == 2 and parts[0].strip() == prerequisite and not parts[1].strip().startswith("F"):
                    passed = True
            if not passed:
                return f"refused: needs {prerequisite}"
        mine = ENROLMENTS.setdefault(student_id, [])
        if len(mine) >= 5:
            return "refused: too many courses"
        if course in mine:
            return "refused: already enrolled"
        taken = sum(1 for courses in ENROLMENTS.values() if course in courses)
        if taken >= capacity:
            return "refused: course full"
        mine.append(course)
        print(f"MAIL {name}: enrolled in {course}")
        return "enrolled"
