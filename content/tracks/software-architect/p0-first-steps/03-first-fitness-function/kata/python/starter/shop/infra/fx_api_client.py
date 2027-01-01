from decimal import Decimal

_QUOTES = {"USDEUR": Decimal("0.92"), "GBPEUR": Decimal("1.17"), "BRLEUR": Decimal("0.17")}


class FxApiClient:
    """Stands in for a currency HTTP API: in production it needs a network and a key.

    Do not change it.
    """

    def quote(self, pair: str) -> Decimal:
        """The price of one unit of the first currency in the second, such as "USDEUR"."""
        if pair not in _QUOTES:
            raise ValueError(f"no quote for {pair}")
        return _QUOTES[pair]
