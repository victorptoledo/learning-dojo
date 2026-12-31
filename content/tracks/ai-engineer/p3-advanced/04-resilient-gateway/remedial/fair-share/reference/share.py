import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass

WINDOW = 60


class TryLater(Exception):
    def __init__(self, seconds: float) -> None:
        super().__init__(f"try again in {seconds:.1f} seconds")
        self.seconds = seconds


@dataclass(eq=False)
class Ticket:
    team: str
    at: float
    input_tokens: int
    tokens: int
    open: bool = True


class Shares:
    def __init__(self, limits: dict[str, int], now: Callable[[], float] = time.monotonic) -> None:
        self._limits = dict(limits)
        self._now = now
        # The oldest ticket of each team is first.
        self._tickets: dict[str, deque[Ticket]] = {team: deque() for team in limits}

    def reserve(self, team: str, input_tokens: int, max_output: int) -> Ticket:
        tokens = input_tokens + max_output
        if tokens > self._limits[team]:
            raise ValueError(f"{tokens} tokens never fit into {self._limits[team]}")
        missing = tokens - self.left(team)
        if missing > 0:
            raise TryLater(self._wait(team, missing))
        ticket = Ticket(team, self._now(), input_tokens, tokens)
        self._tickets[team].append(ticket)
        return ticket

    def _wait(self, team: str, missing: int) -> float:
        for ticket in self._tickets[team]:
            missing -= ticket.tokens
            if missing <= 0:
                return ticket.at + WINDOW - self._now()
        raise AssertionError("a request that fits the limit always fits an empty window")

    def _close(self, ticket: Ticket, tokens: int) -> None:
        if not ticket.open:
            raise ValueError("this ticket was used already")
        ticket.open = False
        ticket.tokens = tokens

    def settle(self, ticket: Ticket, output_tokens: int) -> None:
        self._close(ticket, ticket.input_tokens + output_tokens)

    def cancel(self, ticket: Ticket) -> None:
        self._close(ticket, 0)

    def left(self, team: str) -> int:
        tickets = self._tickets[team]
        while tickets and self._now() - tickets[0].at >= WINDOW:
            tickets.popleft()
        return self._limits[team] - sum(ticket.tokens for ticket in tickets)
