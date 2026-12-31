from decimal import ROUND_HALF_EVEN

from shop.domain.exchange_rates import ExchangeRates
from shop.infra.fx_api_client import FxApiClient
from shop.infra.fx_api_rates import FxApiRates


class PriceConverter:
    """Converts prices to euros, which is what the accounts are kept in."""

    def __init__(self, rates: ExchangeRates | None = None) -> None:
        self._rates = rates or FxApiRates(FxApiClient())

    def to_euro_cents(self, cents: int, currency: str) -> int:
        if currency == "EUR":
            return cents
        rate = self._rates.to_euro(currency)
        return int((cents * rate).to_integral_value(rounding=ROUND_HALF_EVEN))
