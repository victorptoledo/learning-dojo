class LegacyPayClient:
    """The payment provider's SDK, version 2 from 2011. You cannot change it: it is a library.

    Amounts are strings with two decimals ("12.50"), currencies are ISO codes, and the result
    of a payment is a status code. After an accepted payment, `last_reference()` gives the
    provider's reference."""

    OK = 0
    DECLINED = 1
    BUSY = 2

    def __init__(self) -> None:
        self._counter = 0
        self._last_reference: str | None = None

    def submit(self, account: str, amount: str, currency_code: str) -> int:
        self._counter += 1
        self._last_reference = f"LP-{self._counter}"
        return self.OK

    def last_reference(self) -> str | None:
        return self._last_reference
