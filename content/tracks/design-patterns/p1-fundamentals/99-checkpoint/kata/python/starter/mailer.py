from typing import Protocol


class Mailer(Protocol):
    """The mail library's interface. You cannot change it."""

    def send(self, address: str, subject: str, body: str) -> None: ...
