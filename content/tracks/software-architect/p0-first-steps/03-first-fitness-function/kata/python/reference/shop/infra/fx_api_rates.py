from decimal import Decimal

from shop.infra.fx_api_client import FxApiClient


class FxApiRates:
    """The adapter: the domain's port, provided by the currency API."""

    def __init__(self, client: FxApiClient) -> None:
        self._client = client

    def to_euro(self, currency: str) -> Decimal:
        return self._client.quote(currency + "EUR")
