from collections.abc import Callable
from datetime import datetime, timedelta

from legacy_sms_gateway import LegacySmsGateway
from mailer import Mailer
from messages import DeliveryError, Message


class Notifier:
    """Sends notifications. Every channel is a branch of one match, the SMS library's quirks
    are handled inline, and duplicate suppression is tangled with sending, so adding a channel
    or turning suppression off for one of them means editing this method."""

    def __init__(self, sms: LegacySmsGateway, mailer: Mailer, clock: Callable[[], datetime]) -> None:
        self.sms = sms
        self.mailer = mailer
        self.clock = clock
        self.last_sent: dict[str, datetime] = {}

    def send(self, message: Message) -> None:
        key = f"{message.channel}|{message.to}|{message.text}"
        now = self.clock()
        last = self.last_sent.get(key)
        if last is not None and now - last < timedelta(minutes=10):
            return
        match message.channel:
            case "sms":
                digits = message.to.replace("+", "").replace(" ", "")
                body = message.text
                if len(body) > 160:
                    body = body[:157] + "..."
                if not self.sms.send_sms(digits, body):
                    raise DeliveryError(f"sms to {message.to} failed")
            case "email":
                subject, _, body = message.text.partition("\n")
                self.mailer.send(message.to, subject, body)
            case _:
                raise ValueError(f"unknown channel: {message.channel}")
        self.last_sent[key] = now
