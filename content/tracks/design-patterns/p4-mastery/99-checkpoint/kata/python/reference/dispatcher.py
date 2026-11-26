"""Sends notifications now, or holds the ones that wait for the end of quiet hours."""

from dataclasses import dataclass

from channel import Channel

QUIET_FROM = 22
QUIET_UNTIL = 7


@dataclass(frozen=True)
class _Message:
    channel: Channel
    text: str


def _is_quiet(hour: int) -> bool:
    return hour >= QUIET_FROM or hour < QUIET_UNTIL


def _check_hour(hour: int) -> None:
    if hour < 0 or hour > 23:
        raise ValueError("hour must be 0-23")


class Dispatcher:
    def __init__(self) -> None:
        self._sent: list[str] = []
        self._held: list[_Message] = []
        self._cost_cents = 0

    def send(self, channel_name: str, user: str, text: str | None, hour: int) -> bool:
        """Sends now, or holds an SMS or push during quiet hours. Returns whether it was sent."""
        channel = Channel.parse(channel_name)
        if text is None or not text.strip():
            raise ValueError("text is required")
        _check_hour(hour)
        message = _Message(channel, channel.format(user, text))
        if channel.waits_for_quiet_hours() and _is_quiet(hour):
            self._held.append(message)
            return False
        self._deliver(message)
        return True

    def release_held(self, hour: int) -> int:
        """Outside quiet hours, sends everything held, in order. Returns how many were sent."""
        _check_hour(hour)
        if _is_quiet(hour):
            return 0
        released = len(self._held)
        for message in self._held:
            self._deliver(message)
        self._held.clear()
        return released

    def sent(self) -> list[str]:
        return list(self._sent)

    def held(self) -> list[str]:
        return [message.text for message in self._held]

    def cost_cents(self) -> int:
        return self._cost_cents

    def _deliver(self, message: _Message) -> None:
        self._sent.append(message.text)
        self._cost_cents += message.channel.cost_cents()
