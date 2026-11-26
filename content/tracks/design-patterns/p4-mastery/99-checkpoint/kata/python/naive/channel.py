"""A way to reach a user. The type code became a closed family: each channel owns its format,
its price and whether it waits for quiet hours."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


class Channel(ABC):
    @abstractmethod
    def format(self, user: str, text: str) -> str: ...

    @abstractmethod
    def cost_cents(self) -> int: ...

    @abstractmethod
    def waits_for_quiet_hours(self) -> bool: ...

    @staticmethod
    def parse(name: str) -> "Channel":
        channel = {"email": Email, "sms": Sms, "push": Push}.get(name)
        if channel is None:
            raise ValueError(f"unknown channel: {name}")
        return channel()


@dataclass(frozen=True)
class Email(Channel):
    def format(self, user: str, text: str) -> str:
        return f"EMAIL {user}: {text}"

    def cost_cents(self) -> int:
        return 0

    def waits_for_quiet_hours(self) -> bool:
        return False


@dataclass(frozen=True)
class Sms(Channel):
    MAX_LENGTH = 160

    def format(self, user: str, text: str) -> str:
        body = text if len(text) <= self.MAX_LENGTH else text[: self.MAX_LENGTH - 3] + "..."
        return f"SMS {user}: {body}"

    def cost_cents(self) -> int:
        return 5

    def waits_for_quiet_hours(self) -> bool:
        return True


@dataclass(frozen=True)
class Push(Channel):
    TITLE_LENGTH = 40

    def format(self, user: str, text: str) -> str:
        return f"PUSH {user}: {text[: self.TITLE_LENGTH]}"

    def cost_cents(self) -> int:
        return 1

    def waits_for_quiet_hours(self) -> bool:
        return True
