"""Kafka, RabbitMQ, SQS... Written for you."""

from dataclasses import dataclass
from typing import Protocol


class BrokerUnavailable(Exception):
    """The message was not published."""


class MessageBroker(Protocol):
    def publish(self, event_id: str, type: str, payload: str) -> None:
        """Publishes a message, or raises BrokerUnavailable."""
        ...


@dataclass(frozen=True, slots=True)
class Message:
    event_id: str
    type: str
    payload: str


class FakeBroker:
    """Remembers what it published, and fails the next `failures_left` times."""

    def __init__(self) -> None:
        self.published: list[Message] = []
        self.failures_left = 0

    def publish(self, event_id: str, type: str, payload: str) -> None:
        if self.failures_left > 0:
            self.failures_left -= 1
            raise BrokerUnavailable("broker unavailable")
        self.published.append(Message(event_id, type, payload))
