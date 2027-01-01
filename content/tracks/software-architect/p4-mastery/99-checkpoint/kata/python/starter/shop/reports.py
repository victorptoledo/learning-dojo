from legacy.price_engine import PriceEngine


class SalesReport:
    """Prices the catalogue at guest prices for the monthly report. Do not change it.

    It still calls the legacy engine: migrating it is next quarter's work, so it stays in the
    fitness baseline.
    """

    def __init__(self) -> None:
        self._engine = PriceEngine()

    def guest_price_cents(self, category_code: str, unit_price_cents: int, quantity: int) -> int:
        return self._engine.calc(category_code, unit_price_cents, quantity, "G")
