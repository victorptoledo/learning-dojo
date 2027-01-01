import re

CODE = re.compile(r"[A-Z]{1,8}")


class FlightNetwork:
    """Airports joined by one-way routes, each with a price."""

    def __init__(self) -> None:
        raise NotImplementedError("todo flight network")

    def add_airport(self, code: str) -> None:
        """Adds an airport without routes; adding a known one does nothing."""
        raise NotImplementedError("todo add airport")

    def add_route(self, start: str, to: str, price: int) -> None:
        """Adds a one-way route, and its airports when they are new."""
        raise NotImplementedError("todo add route")

    def connected(self, a: str, b: str) -> bool:
        """Whether a chain of routes, in either direction, joins the airports."""
        raise NotImplementedError("todo connected")

    def cheapest(self, start: str, to: str) -> int:
        """The lowest total price from one airport to another, or -1."""
        raise NotImplementedError("todo cheapest")

    def cheapest_within(self, start: str, to: str, max_flights: int) -> int:
        """The lowest total price with at most this number of flights, or -1."""
        raise NotImplementedError("todo cheapest within")

    def suggest(self, prefix: str, limit: int) -> list[str]:
        """The codes with this prefix, the most routes first, then by code."""
        raise NotImplementedError("todo suggest")

    def network_cost(self) -> int:
        """The lowest total price of routes, both ways, that join every airport, or -1."""
        raise NotImplementedError("todo network cost")
