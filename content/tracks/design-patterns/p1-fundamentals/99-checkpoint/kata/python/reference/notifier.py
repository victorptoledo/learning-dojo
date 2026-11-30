from collections.abc import Callable, Mapping
from datetime import datetime, timedelta
from types import MappingProxyType

from channel import Channel
from deduplicating_channel import DeduplicatingChannel
from email_channel import EmailChannel
from legacy_sms_gateway import LegacySmsGateway
from mailer import Mailer
from messages import Message
from sms_channel import SmsChannel


class Notifier:
    """Routes each message to the channel named in it. Channels arrive from outside."""

    def __init__(self, channels: Mapping[str, Channel]) -> None:
        self._channels = MappingProxyType(dict(channels))

    @classmethod
    def standard(cls, operator: LegacySmsGateway, mailer: Mailer, clock: Callable[[], datetime]) -> "Notifier":
        """The production wiring: SMS and email, each suppressing duplicates for ten minutes."""
        window = timedelta(minutes=10)
        return cls({
            "sms": DeduplicatingChannel(SmsChannel(operator), clock, window),
            "email": DeduplicatingChannel(EmailChannel(mailer), clock, window),
        })

    def send(self, message: Message) -> None:
        channel = self._channels.get(message.channel)
        if channel is None:
            raise ValueError(f"unknown channel: {message.channel}")
        channel.deliver(message)

    def channels(self) -> list[str]:
        return sorted(self._channels)
