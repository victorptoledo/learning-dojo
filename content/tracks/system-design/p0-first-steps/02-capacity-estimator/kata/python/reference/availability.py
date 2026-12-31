"""Availability of compositions. Availabilities are fractions: 0.999 means 99.9 %."""

import math
from datetime import timedelta

SECONDS_PER_YEAR = 365 * 86_400


def serial(*parts: float) -> float:
    """All parts are needed: the availabilities multiply."""
    if not parts:
        raise ValueError("at least one part is needed")
    return math.prod(_fraction(part) for part in parts)


def parallel(each: float, copies: int) -> float:
    """Any one of the independent copies is enough."""
    _fraction(each)
    if copies < 1:
        raise ValueError("at least one copy is needed")
    return 1 - (1 - each) ** copies


def downtime_per_year(availability: float) -> timedelta:
    """Downtime in a 365-day year, rounded to whole seconds."""
    return timedelta(seconds=round((1 - _fraction(availability)) * SECONDS_PER_YEAR))


def _fraction(value: float) -> float:
    if not 0 <= value <= 1:
        raise ValueError(f"an availability is a fraction between 0 and 1: {value}")
    return value
