from mailer import Mailer
from messages import Message


class EmailChannel:
    """Adapter: the first line of the text is the subject, the rest is the body."""

    def __init__(self, mailer: Mailer) -> None:
        self._mailer = mailer

    def deliver(self, message: Message) -> None:
        subject, _, body = message.text.partition("\n")
        self._mailer.send(message.to, subject, body)
