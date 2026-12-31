"""Back-of-the-envelope capacity arithmetic. Every count is rounded up."""

from datetime import timedelta


def requests_per_second(daily_users: int, requests_per_user_per_day: int) -> int:
    """Average requests per second over a 86,400-second day."""
    raise NotImplementedError("todo requests per second")


def peak(average: int, factor: float) -> int:
    """The peak load: average times factor (factor at least 1)."""
    raise NotImplementedError("todo peak")


def storage_bytes(items_per_day: int, bytes_per_item: int, days: int, replicas: int) -> int:
    """Total bytes stored over the days, every replica counted."""
    raise NotImplementedError("todo storage")


def servers_needed(peak_rps: int, rps_per_server: int, max_utilization_percent: int) -> int:
    """Servers so that none runs above the utilization at peak, plus one spare."""
    raise NotImplementedError("todo servers")


def in_flight(rps: int, latency: timedelta) -> int:
    """Little's law: requests in flight = throughput times latency."""
    raise NotImplementedError("todo in flight")
