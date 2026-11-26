"""Works, but keeps the held messages and their channels in two parallel lists."""

from channel import Channel

QUIET_FROM = 22
QUIET_UNTIL = 7


def _is_quiet(hour: int) -> bool:
    return hour >= QUIET_FROM or hour < QUIET_UNTIL


def _check_hour(hour: int) -> None:
    if hour < 0 or hour > 23:
        raise ValueError("hour must be 0-23")


class Dispatcher:
    def __init__(self) -> None:
        self._sent: list[str] = []
        self._held: list[str] = []
        self._held_channels: list[Channel] = []
        self._cost_cents = 0

    def send(self, channel_name: str, user: str, text: str | None, hour: int) -> bool:
        """Sends now, or holds an SMS or push during quiet hours. Returns whether it was sent."""
        channel = Channel.parse(channel_name)
        if text is None or not text.strip():
            raise ValueError("text is required")
        _check_hour(hour)
        message = channel.format(user, text)
        if channel.waits_for_quiet_hours() and _is_quiet(hour):
            self._held.append(message)
            self._held_channels.append(channel)
            return False
        self._deliver(channel, message)
        return True

    def release_held(self, hour: int) -> int:
        """Outside quiet hours, sends everything held, in order. Returns how many were sent."""
        _check_hour(hour)
        if _is_quiet(hour):
            return 0
        released = len(self._held)
        for channel, message in zip(self._held_channels, self._held, strict=True):
            self._deliver(channel, message)
        self._held.clear()
        self._held_channels.clear()
        return released

    def sent(self) -> list[str]:
        return list(self._sent)

    def held(self) -> list[str]:
        return list(self._held)

    def cost_cents(self) -> int:
        return self._cost_cents

    def _deliver(self, channel: Channel, message: str) -> None:
        self._sent.append(message)
        self._cost_cents += channel.cost_cents()
