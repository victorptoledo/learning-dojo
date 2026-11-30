"""Mail, for now, is a line on the console."""

from domain.model import Student


class ConsoleNotifier:
    def send(self, student: Student, message: str) -> None:
        print(f"MAIL {student.name}: {message}")
