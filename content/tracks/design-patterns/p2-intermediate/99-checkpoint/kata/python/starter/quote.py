from dataclasses import dataclass


@dataclass(frozen=True)
class Quote:
    """A priced quote: who it is for, the final amount in cents and the adjustments applied, in
    order."""

    customer: str
    cents: int
    adjustments: tuple[str, ...] = ()
