from typing import Protocol, runtime_checkable

from messages import Message


@runtime_checkable
class Channel(Protocol):
    """One way of reaching people: the strategy the notifier picks by name."""

    def deliver(self, message: Message) -> None:
        """Delivers the message or raises DeliveryError."""
        ...
