"""The composition root: the only module that knows both the domain and the adapters."""

from adapters.console_notifier import ConsoleNotifier
from adapters.gradebook_transcripts import GradebookTranscripts
from adapters.in_memory import InMemoryEnrolments, InMemoryStudents
from domain.enrolment_service import EnrolmentService
from legacy.gradebook import LegacyGradebook


def enrolment_service(
    students: InMemoryStudents, enrolments: InMemoryEnrolments, gradebook: LegacyGradebook
) -> EnrolmentService:
    return EnrolmentService(students, enrolments, GradebookTranscripts(gradebook), ConsoleNotifier())
