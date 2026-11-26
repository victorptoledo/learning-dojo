import ast
from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from channel import Channel
from deduplicating_channel import DeduplicatingChannel
from email_channel import EmailChannel
from legacy_sms_gateway import LegacySmsGateway
from messages import DeliveryError, Message
from notifier import Notifier
from sms_channel import SmsChannel


class HandClock:
    """A clock the test moves by hand."""

    def __init__(self) -> None:
        self.now = datetime(2026, 5, 1, 9, 0, tzinfo=UTC)

    def advance(self, delta: timedelta) -> None:
        self.now += delta

    def __call__(self) -> datetime:
        return self.now


class RecordingOperator(LegacySmsGateway):
    def __init__(self) -> None:
        self.sent: list[str] = []
        self.up = True

    def send_sms(self, digits: str, body: str) -> bool:
        self.sent.append(f"{digits}:{body}")
        return self.up and super().send_sms(digits, body)


class Mailbox:
    def __init__(self, show: Callable[[str, str, str], str]) -> None:
        self.show = show
        self.mails: list[str] = []

    def send(self, address: str, subject: str, body: str) -> None:
        self.mails.append(self.show(address, subject, body))


class FnChannel:
    def __init__(self, deliver: Callable[[Message], None]) -> None:
        self._deliver = deliver

    def deliver(self, message: Message) -> None:
        self._deliver(message)


def notifier_class() -> ast.ClassDef:
    tree = ast.parse(Path("notifier.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "Notifier":
            return node
    pytest.fail("notifier.py should define the class Notifier")


def called(tree: ast.AST) -> set[str]:
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            names.add(func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", ""))
    return names


def test_sms_numbers_are_cleaned_and_long_texts_cut():
    operator = RecordingOperator()
    sms = SmsChannel(operator)
    sms.deliver(Message("sms", "+44 20 7946 0000", "a" * 160))
    sms.deliver(Message("sms", "351912345678", "b" * 161))
    assert operator.sent == ["442079460000:" + "a" * 160, "351912345678:" + "b" * 157 + "..."]


def test_a_failed_sms_becomes_an_exception():
    operator = RecordingOperator()
    operator.up = False
    with pytest.raises(DeliveryError, match="^sms to \\+1 555 failed$"):
        SmsChannel(operator).deliver(Message("sms", "+1 555", "hi"))


def test_email_splits_subject_and_body():
    mailbox = Mailbox(lambda address, subject, body: f"{address}|{subject}|{body}")
    email = EmailChannel(mailbox)
    email.deliver(Message("email", "a@x.org", "Only a subject"))
    email.deliver(Message("email", "b@x.org", "Subject\nline one\nline two"))
    assert mailbox.mails == ["a@x.org|Only a subject|", "b@x.org|Subject|line one\nline two"]


def test_duplicates_are_dropped_only_inside_the_window():
    clock = HandClock()
    delivered: list[Message] = []
    channel = DeduplicatingChannel(FnChannel(delivered.append), clock, timedelta(minutes=10))
    hello = Message("push", "dev-1", "hello")
    channel.deliver(hello)
    clock.advance(timedelta(minutes=9))
    channel.deliver(hello)
    channel.deliver(Message("push", "dev-2", "hello"))
    channel.deliver(Message("push", "dev-1", "hello again"))
    clock.advance(timedelta(minutes=1))
    channel.deliver(hello)
    assert delivered == [hello, Message("push", "dev-2", "hello"), Message("push", "dev-1", "hello again"), hello]
    with pytest.raises(ValueError):
        DeduplicatingChannel(FnChannel(delivered.append), clock, timedelta(0))


def test_a_failed_delivery_is_not_remembered():
    clock = HandClock()
    attempts = []

    def flaky(message: Message) -> None:
        attempts.append(message)
        if len(attempts) == 1:
            raise DeliveryError("down")

    channel = DeduplicatingChannel(FnChannel(flaky), clock, timedelta(minutes=10))
    message = Message("sms", "1", "x")
    with pytest.raises(DeliveryError):
        channel.deliver(message)
    channel.deliver(message)
    channel.deliver(message)
    assert len(attempts) == 2, "the retry after a failure goes through, the duplicate after it does not"


def test_new_channels_plug_in_without_changing_the_notifier():
    pushed: list[Message] = []
    notifier = Notifier({"push": FnChannel(pushed.append)})
    notifier.send(Message("push", "dev", "hi"))
    assert pushed == [Message("push", "dev", "hi")]
    assert notifier.channels() == ["push"]
    with pytest.raises(ValueError, match="^unknown channel: sms$"):
        notifier.send(Message("sms", "1", "x"))


def test_the_standard_wiring_behaves_like_the_old_notifier():
    clock = HandClock()
    operator = RecordingOperator()
    mailbox = Mailbox(lambda address, subject, body: f"{address}|{subject}")
    notifier = Notifier.standard(operator, mailbox, clock)
    assert notifier.channels() == ["email", "sms"]
    sms = Message("sms", "+351 91", "code 1")
    notifier.send(sms)
    notifier.send(sms)
    notifier.send(Message("email", "a@x.org", "code 1"))
    notifier.send(Message("email", "a@x.org", "code 1"))
    clock.advance(timedelta(minutes=10))
    notifier.send(sms)
    assert operator.sent == ["35191:code 1", "35191:code 1"]
    assert mailbox.mails == ["a@x.org|code 1"]


def test_structure_routing_sending_and_suppressing_live_in_separate_classes():
    inner = FnChannel(lambda message: None)
    for channel in (SmsChannel(RecordingOperator()), EmailChannel(Mailbox(lambda *parts: "")),
                    DeduplicatingChannel(inner, HandClock(), timedelta(minutes=1))):
        assert isinstance(channel, Channel), f"{type(channel).__name__} should satisfy Channel"
    held = list(vars(Notifier({"push": inner})).values())
    assert len(held) == 1 and isinstance(held[0], Mapping), "Notifier should hold only its channels"
    code = notifier_class()
    for node in ast.walk(code):
        assert not isinstance(node, ast.Match), "Notifier should only look the channel up; found match"
        if isinstance(node, ast.Compare):
            assert all(isinstance(op, (ast.Is, ast.IsNot, ast.In, ast.NotIn)) for op in node.ops), (
                "Notifier should only look the channel up; found a comparison (names or times)"
            )
    assert not {"isinstance", "send_sms", "send"} & called(code), (
        "Notifier should only look the channel up and hand the message over"
    )
    assert inner in vars(DeduplicatingChannel(inner, HandClock(), timedelta(minutes=1))).values(), (
        "DeduplicatingChannel should wrap another Channel"
    )
    for module in Path(".").glob("*.py"):
        if module.name not in ("sms_channel.py", "legacy_sms_gateway.py"):
            assert "send_sms(" not in module.read_text(encoding="utf-8"), (
                f"only SmsChannel may call the operator library: {module.name}"
            )
