from dataclasses import dataclass


@dataclass(frozen=True)
class Message:
    """A notification: the channel to use ("sms", "email" ...), the recipient and the text."""

    channel: str
    to: str
    text: str


class DeliveryError(Exception):
    """A channel could not deliver a message."""
