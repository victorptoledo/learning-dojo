"""Availability of compositions. Availabilities are fractions: 0.999 means 99.9 %."""

from datetime import timedelta


def serial(*parts: float) -> float:
    """All parts are needed: the availabilities multiply."""
    raise NotImplementedError("todo serial")


def parallel(each: float, copies: int) -> float:
    """Any one of the independent copies is enough."""
    raise NotImplementedError("todo parallel")


def downtime_per_year(availability: float) -> timedelta:
    """Downtime in a 365-day year, rounded to whole seconds."""
    raise NotImplementedError("todo downtime")
