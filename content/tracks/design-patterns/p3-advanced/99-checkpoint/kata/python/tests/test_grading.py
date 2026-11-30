import ast
from pathlib import Path

import pytest
from adapters.gradebook_transcripts import GradebookTranscripts
from adapters.in_memory import InMemoryEnrolments, InMemoryStudents
from app import enrolment_service
from domain import ports, rules
from domain.enrolment_service import EnrolmentService
from domain.model import Applicant, Course, Grade, Student
from domain.specification import Specification, spec
from legacy.gradebook import LegacyGradebook

ALGEBRA = Course("MATH201", 2, 20, "MATH101")
ART = Course("ART100", 30, 0)


class Grades:
    def __init__(self) -> None:
        self.by_student: dict[str, list[Grade]] = {}

    def of(self, student_id: str) -> list[Grade]:
        return self.by_student.get(student_id, [])


class Mailbox:
    def __init__(self) -> None:
        self.mails: list[str] = []

    def send(self, student: Student, message: str) -> None:
        self.mails.append(f"{student.name}: {message}")


class World:
    def __init__(self) -> None:
        self.students = InMemoryStudents()
        self.enrolments = InMemoryEnrolments()
        self.grades = Grades()
        self.mailbox = Mailbox()
        self.service = EnrolmentService(self.students, self.enrolments, self.grades, self.mailbox)

    def student(self, student_id: str, credits: int) -> Student:
        student = Student(student_id, f"name-{student_id}", credits)
        self.students.add(student)
        return student


@pytest.fixture
def world() -> World:
    return World()


def applicant(credits: int, transcript=(), courses=()) -> Applicant:
    return Applicant(Student("x", "X", credits), tuple(transcript), tuple(courses))


# ---- the use case ---------------------------------------------------------------


def test_a_student_who_meets_every_rule_is_enrolled_and_told(world):
    world.student("s1", 30)
    world.grades.by_student["s1"] = [Grade("MATH101", 3.3)]
    assert world.service.enrol("s1", ALGEBRA) == "enrolled"
    assert world.enrolments.courses_of("s1") == ["MATH201"]
    assert world.mailbox.mails == ["name-s1: enrolled in MATH201"]


def test_an_unknown_student_is_an_error(world):
    with pytest.raises(ValueError, match="^unknown student: ghost$"):
        world.service.enrol("ghost", ART)


def test_refusals_come_in_the_order_of_the_rules(world):
    world.student("low", 10)
    assert world.service.enrol("low", ALGEBRA) == "refused: needs 20 credits", "credits are checked first"
    world.student("nopre", 20)
    assert world.service.enrol("nopre", ALGEBRA) == "refused: needs MATH101", "exactly the minimum is enough credits"
    world.student("failed", 40)
    world.grades.by_student["failed"] = [Grade("MATH101", 0.0)]
    assert world.service.enrol("failed", ALGEBRA) == "refused: needs MATH101", "an F does not pass the prerequisite"
    world.student("busy", 40)
    for course in ("A1", "A2", "A3", "A4", "A5"):
        world.enrolments.add("busy", course)
    assert world.service.enrol("busy", ART) == "refused: too many courses"
    world.student("twice", 40)
    world.enrolments.add("twice", "ART100")
    assert world.service.enrol("twice", ART) == "refused: already enrolled"


def test_a_full_course_is_refused_last(world):
    for student_id in ("a", "b", "c"):
        world.student(student_id, 40)
        world.grades.by_student[student_id] = [Grade("MATH101", 0.7)]
    assert world.service.enrol("a", ALGEBRA) == "enrolled", "a D- passes"
    assert world.service.enrol("b", ALGEBRA) == "enrolled"
    assert world.service.enrol("c", ALGEBRA) == "refused: course full"


def test_a_refusal_records_nothing_and_tells_nobody(world):
    world.student("low", 0)
    world.service.enrol("low", ALGEBRA)
    assert world.enrolments.courses_of("low") == []
    assert world.enrolments.count_in("MATH201") == 0
    assert world.mailbox.mails == []


def test_courses_validate_themselves():
    with pytest.raises(ValueError, match="^course code is required$"):
        Course(" ", 1, 0)
    with pytest.raises(ValueError):
        Course("X", 0, 0)
    with pytest.raises(ValueError):
        Course("X", 1, -1)


# ---- specifications -------------------------------------------------------------


def test_specifications_combine_with_and_or_and_not():
    even = spec(lambda n: n % 2 == 0)
    positive = spec(lambda n: n > 0)
    assert (even & positive).is_satisfied_by(4)
    assert not (even & positive).is_satisfied_by(-4)
    assert (even | positive).is_satisfied_by(3)
    assert not (even | positive).is_satisfied_by(-3)
    assert (~even).is_satisfied_by(3)
    assert not (~even).is_satisfied_by(2)
    assert (~even & ~positive).is_satisfied_by(-3)
    assert isinstance(even & positive, Specification)


def test_each_rule_is_a_specification_on_its_own():
    assert isinstance(rules.has_credits(20), Specification)
    assert rules.has_credits(20).is_satisfied_by(applicant(20))
    assert not rules.has_credits(20).is_satisfied_by(applicant(19))

    transcript = [Grade("MATH101", 0.7), Grade("PHYS101", 0.0)]
    assert rules.passed("MATH101").is_satisfied_by(applicant(0, transcript))
    assert not rules.passed("PHYS101").is_satisfied_by(applicant(0, transcript))
    assert not rules.passed("CHEM101").is_satisfied_by(applicant(0, transcript))

    assert rules.taking_fewer_than(2).is_satisfied_by(applicant(0, courses=["A"]))
    assert not rules.taking_fewer_than(2).is_satisfied_by(applicant(0, courses=["A", "B"]))
    assert rules.enrolled_in("A").is_satisfied_by(applicant(0, courses=["A"]))
    assert not rules.enrolled_in("B").is_satisfied_by(applicant(0, courses=["A"]))


def test_a_course_lists_its_requirements_in_order():
    assert [r.reason for r in rules.for_course(ALGEBRA)] == [
        "needs 20 credits",
        "needs MATH101",
        "too many courses",
        "already enrolled",
    ]
    assert [r.reason for r in rules.for_course(ART)] == ["needs 0 credits", "too many courses", "already enrolled"], (
        "no prerequisite, no prerequisite rule"
    )
    assert rules.MAX_COURSES == 5


# ---- anti-corruption layer ------------------------------------------------------


def test_the_gradebook_is_translated_into_grade_points():
    gradebook = LegacyGradebook()
    gradebook.put("s1", "MATH101:B+;PHYS201:C;;broken;CHEM:Q;BIO:A+;ART:F-;HIST:D-;GEO:B-; LAT : A")
    grades = GradebookTranscripts(gradebook).of("s1")
    assert [g.course for g in grades] == ["MATH101", "PHYS201", "BIO", "ART", "HIST", "GEO", "LAT"], (
        "broken entries and unknown letters are skipped"
    )
    assert [g.points for g in grades] == pytest.approx([3.3, 2.0, 4.0, 0.0, 0.7, 2.7, 4.0])
    assert all(isinstance(g, Grade) for g in grades)
    assert GradebookTranscripts(gradebook).of("nobody") == []


def test_the_composition_root_wires_the_real_adapters():
    students, enrolments, gradebook = InMemoryStudents(), InMemoryEnrolments(), LegacyGradebook()
    root = enrolment_service(students, enrolments, gradebook)
    students.add(Student("s9", "Rui", 25))
    gradebook.put("s9", "MATH101:D")
    assert root.enrol("s9", ALGEBRA) == "enrolled"
    students.add(Student("s8", "Eva", 25))
    gradebook.put("s8", "MATH101:F")
    assert root.enrol("s8", ALGEBRA) == "refused: needs MATH101"


# ---- structure ------------------------------------------------------------------


def identifiers(path: Path) -> set[str]:
    """Every name, attribute and parameter in a module: strings and comments do not count."""
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Name):
            found.add(node.id)
        elif isinstance(node, ast.Attribute):
            found.add(node.attr)
        elif isinstance(node, ast.arg):
            found.add(node.arg)
    return found


def imported_modules(path: Path) -> set[str]:
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module)
    return found


def test_structure_the_ports_are_protocols_and_the_service_holds_only_them(world):
    for name in ("Students", "Enrolments", "Transcripts", "Notifier"):
        port = getattr(ports, name, None)
        assert port is not None and getattr(port, "_is_protocol", False), f"domain.ports.{name} should be a Protocol"
    held = list(vars(world.service).values())
    expected = [world.students, world.enrolments, world.grades, world.mailbox]
    assert sorted(map(id, held)) == sorted(map(id, expected)), "EnrolmentService holds its four ports and nothing else"
    assert isinstance(world.students, ports.Students) and isinstance(world.enrolments, ports.Enrolments)
    assert isinstance(GradebookTranscripts(LegacyGradebook()), ports.Transcripts)


def test_structure_the_rules_live_in_specifications_not_in_the_service():
    path = Path("domain/enrolment_service.py")
    for name in identifiers(path):
        lowered = name.lower()
        assert "credits" not in lowered and "points" not in lowered, (
            f"EnrolmentService should not mention {name}: the rules live in domain/rules.py"
        )
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        assert not isinstance(node, (ast.Assign, ast.AnnAssign)), "domain/enrolment_service.py should hold no module state"
        if isinstance(node, ast.ClassDef):
            for item in node.body:
                assert not isinstance(item, (ast.Assign, ast.AnnAssign)), "EnrolmentService should hold no class state"


def test_structure_the_domain_depends_on_nothing_outside_it():
    domain = [p for p in sorted(Path("domain").glob("*.py")) if p.name != "__init__.py"]
    assert len(domain) >= 5, "expected the model, the specification, the rules, the ports and the service in domain/"
    for path in domain:
        for module in imported_modules(path):
            assert not module.startswith(("adapters", "legacy", "app")), f"{path} must not depend on {module}"
        names = identifiers(path)
        assert "print" not in names, f"{path} must not print: that is an adapter's job"
        for name in names:
            assert not name.startswith("InMemory") and name != "LegacyGradebook", f"{path} should not mention {name}"
    for path in Path(".").rglob("*.py"):
        if path.parts[0] in ("adapters", "legacy", "tests", ".venv") or path.name == "app.py":
            continue
        assert "LegacyGradebook" not in path.read_text(encoding="utf-8"), f"{path} should not know the gradebook"
