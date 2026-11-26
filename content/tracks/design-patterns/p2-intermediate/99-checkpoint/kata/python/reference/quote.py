from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Quote:
    """A priced quote: who it is for, the final amount in cents and the adjustments applied, in
    order."""

    customer: str
    cents: int
    adjustments: tuple[str, ...] = ()

    def adjusted(self, new_cents: int, adjustment: str) -> "Quote":
        """A copy with a new amount and one more adjustment."""
        return replace(self, cents=new_cents, adjustments=(*self.adjustments, adjustment))
