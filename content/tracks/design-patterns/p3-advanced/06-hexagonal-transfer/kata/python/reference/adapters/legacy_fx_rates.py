from decimal import ROUND_HALF_EVEN, Decimal, localcontext

from domain.model import RateUnavailable
from legacy.fx_feed import LegacyFxFeed


class LegacyFxRates:
    """Anti-corruption layer: turns the 2009 feed's "EURUSD=1.0842" strings and "N/A" answers
    into the domain's Decimal rates and exceptions, and inverts pairs the feed knows only one
    way."""

    def __init__(self, feed: LegacyFxFeed) -> None:
        self._feed = feed

    def rate(self, source: str, target: str) -> Decimal:
        direct = _parse(self._feed.quote(source + target))
        if direct is not None:
            return direct
        inverse = _parse(self._feed.quote(target + source))
        if inverse is not None:
            with localcontext(prec=16):
                return (Decimal(1) / inverse).quantize(Decimal("0.000001"), rounding=ROUND_HALF_EVEN)
        raise RateUnavailable(f"{source} to {target}")


def _parse(answer: str) -> Decimal | None:
    _, equals, rate = answer.partition("=")
    return Decimal(rate) if equals else None
