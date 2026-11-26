from collections.abc import Callable, Mapping
from datetime import datetime, timedelta

from channel import Channel
from email_channel import EmailChannel
from legacy_sms_gateway import LegacySmsGateway
from mailer import Mailer
from messages import Message
from sms_channel import SmsChannel


class Notifier:
    """Naive: the channels are strategies now, but the hub kept the duplicate suppression for
    itself instead of decorating the channels. The structure tests must catch it."""

    def __init__(self, channels: Mapping[str, Channel], clock: Callable[[], datetime] | None = None) -> None:
        self._channels = dict(channels)
        self._clock = clock
        self._last_sent: dict[Message, datetime] = {}

    @classmethod
    def standard(cls, operator: LegacySmsGateway, mailer: Mailer, clock: Callable[[], datetime]) -> "Notifier":
        return cls({"sms": SmsChannel(operator), "email": EmailChannel(mailer)}, clock)

    def send(self, message: Message) -> None:
        channel = self._channels.get(message.channel)
        if channel is None:
            raise ValueError(f"unknown channel: {message.channel}")
        if self._clock is not None:
            last = self._last_sent.get(message)
            if last is not None and self._clock() - last < timedelta(minutes=10):
                return
        channel.deliver(message)
        if self._clock is not None:
            self._last_sent[message] = self._clock()

    def channels(self) -> list[str]:
        return sorted(self._channels)
