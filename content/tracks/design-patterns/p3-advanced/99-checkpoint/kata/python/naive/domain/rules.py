"""Every enrolment rule, as specifications; the service only runs them."""

from dataclasses import dataclass

from domain.model import Applicant, Course
from domain.specification import Specification, spec

MAX_COURSES = 5


@dataclass(frozen=True)
class Requirement:
    """A rule an applicant must meet, and the reason given when they do not."""

    rule: Specification[Applicant]
    reason: str


def has_credits(minimum: int) -> Specification[Applicant]:
    return spec(lambda applicant: applicant.student.credits >= minimum)


def passed(course: str) -> Specification[Applicant]:
    """A grade better than F in the course."""
    return spec(lambda applicant: any(g.course == course and g.points > 0 for g in applicant.transcript))


def taking_fewer_than(courses: int) -> Specification[Applicant]:
    return spec(lambda applicant: len(applicant.enrolments) < courses)


def enrolled_in(course: str) -> Specification[Applicant]:
    return spec(lambda applicant: course in applicant.enrolments)


def for_course(course: Course) -> list[Requirement]:
    """The requirements of a course, in the order their reasons are reported."""
    requirements = [Requirement(has_credits(course.min_credits), f"needs {course.min_credits} credits")]
    if course.prerequisite is not None:
        requirements.append(Requirement(passed(course.prerequisite), f"needs {course.prerequisite}"))
    requirements.append(Requirement(taking_fewer_than(MAX_COURSES), "too many courses"))
    requirements.append(Requirement(~enrolled_in(course.code), "already enrolled"))
    return requirements
