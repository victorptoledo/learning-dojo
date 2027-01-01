from decimal import ROUND_HALF_EVEN

from shop.infra.fx_api_client import FxApiClient


class PriceConverter:
    """Converts prices to euros, which is what the accounts are kept in."""

    def __init__(self) -> None:
        self._client = FxApiClient()

    def to_euro_cents(self, cents: int, currency: str) -> int:
        if currency == "EUR":
            return cents
        rate = self._client.quote(currency + "EUR")
        return int((cents * rate).to_integral_value(rounding=ROUND_HALF_EVEN))
