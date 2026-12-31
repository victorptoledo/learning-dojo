"""Back-of-the-envelope capacity arithmetic. Every count is rounded up."""

import math
from datetime import timedelta

SECONDS_PER_DAY = 86_400
MICROSECOND = timedelta(microseconds=1)


def requests_per_second(daily_users: int, requests_per_user_per_day: int) -> int:
    """Average requests per second over a 86,400-second day."""
    _not_negative(daily_users, "daily users")
    _not_negative(requests_per_user_per_day, "requests per user")
    return _ceil_div(daily_users * requests_per_user_per_day, SECONDS_PER_DAY)


def peak(average: int, factor: float) -> int:
    """The peak load: average times factor (factor at least 1)."""
    _not_negative(average, "average")
    if not factor >= 1:
        raise ValueError("the peak factor must be at least 1")
    return math.ceil(average * factor)


def storage_bytes(items_per_day: int, bytes_per_item: int, days: int, replicas: int) -> int:
    """Total bytes stored over the days, every replica counted."""
    for value in (items_per_day, bytes_per_item, days, replicas):
        _not_negative(value, "a count")
    return items_per_day * bytes_per_item * days * replicas


def servers_needed(peak_rps: int, rps_per_server: int, max_utilization_percent: int) -> int:
    """Servers so that none runs above the utilization at peak, plus one spare."""
    _not_negative(peak_rps, "peak")
    if rps_per_server < 1:
        raise ValueError("a server must handle at least 1 request per second")
    if not 1 <= max_utilization_percent <= 100:
        raise ValueError("utilization must be between 1 and 100 percent")
    return _ceil_div(peak_rps * 100, rps_per_server * max_utilization_percent) + 1


def in_flight(rps: int, latency: timedelta) -> int:
    """Little's law: requests in flight = throughput times latency."""
    _not_negative(rps, "requests per second")
    if latency < timedelta(0):
        raise ValueError("latency cannot be negative")
    return _ceil_div(rps * (latency // MICROSECOND), 1_000_000)


def _ceil_div(a: int, b: int) -> int:
    return -(-a // b)


def _not_negative(value: int, what: str) -> None:
    if value < 0:
        raise ValueError(f"{what} cannot be negative")
