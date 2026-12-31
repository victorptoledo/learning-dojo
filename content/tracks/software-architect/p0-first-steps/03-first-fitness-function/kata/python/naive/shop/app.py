"""The composition root: the one place that knows every package and wires them together."""

from shop.application.place_order import PlaceOrder
from shop.domain.price_converter import PriceConverter
from shop.infra.fx_api_client import FxApiClient
from shop.infra.fx_api_rates import FxApiRates
from shop.infra.order_table import OrderTable


def place_order(table: OrderTable) -> PlaceOrder:
    return PlaceOrder(table, PriceConverter(FxApiRates(FxApiClient())))
