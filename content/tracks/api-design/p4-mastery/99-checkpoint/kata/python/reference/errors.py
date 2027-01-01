"""The client's mistakes; problems.py turns each into a problem detail."""


class InvalidParameter(Exception):
    pass


class InvalidCursor(Exception):
    def __init__(self) -> None:
        super().__init__("this cursor was not issued by this API; start again without one")


class InvoiceNotFound(Exception):
    def __init__(self, invoice_id: int) -> None:
        super().__init__(f"no invoice {invoice_id}")


class KeyMissing(Exception):
    def __init__(self) -> None:
        super().__init__("payments need an Idempotency-Key header, so a retry cannot charge twice")


class KeyReused(Exception):
    def __init__(self) -> None:
        super().__init__("this Idempotency-Key was already used for a different payment")


class AlreadyPaid(Exception):
    def __init__(self, invoice_id: int) -> None:
        super().__init__(f"invoice {invoice_id} is already paid")


class AmountMismatch(Exception):
    def __init__(self, expected: int) -> None:
        super().__init__(f"the payment must be for the invoice's amount, {expected} cents")
