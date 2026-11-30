"""These tests describe the design you are refactoring towards, so they fail to import until
the channel modules exist (see README.md)."""

from datetime import UTC, datetime, timedelta

import pytest
from deduplicating_channel import DeduplicatingChannel
from email_channel import EmailChannel
from legacy_sms_gateway import LegacySmsGateway
from messages import Message
from notifier import Notifier
from sms_channel import SmsChannel


def clock() -> datetime:
    return datetime(2026, 5, 1, 9, 0, tzinfo=UTC)


class ListChannel:
    """A channel that keeps what it delivers."""

    def __init__(self) -> None:
        self.delivered: list[Message] = []

    def deliver(self, message: Message) -> None:
        self.delivered.append(message)


def test_the_sms_channel_adapts_the_operator_library():
    sent = []

    class Operator(LegacySmsGateway):
        def send_sms(self, digits: str, body: str) -> bool:
            sent.append(f"{digits}:{body}")
            return True

    SmsChannel(Operator()).deliver(Message("sms", "+351 912 345 678", "Your code is 1234"))
    assert sent == ["351912345678:Your code is 1234"]


def test_the_notifier_routes_by_channel():
    mails = []

    class Mailbox:
        def send(self, address: str, subject: str, body: str) -> None:
            mails.append(f"{address}|{subject}|{body}")

    notifier = Notifier({"email": EmailChannel(Mailbox())})
    notifier.send(Message("email", "ana@example.com", "Order shipped\nIt arrives Friday."))
    assert mails == ["ana@example.com|Order shipped|It arrives Friday."]
    with pytest.raises(ValueError):
        notifier.send(Message("fax", "x", "y"))


def test_duplicates_are_dropped_by_a_decorator():
    inner = ListChannel()
    channel = DeduplicatingChannel(inner, clock, timedelta(minutes=10))
    message = Message("push", "device-1", "Hello")
    channel.deliver(message)
    channel.deliver(message)
    assert inner.delivered == [message]
