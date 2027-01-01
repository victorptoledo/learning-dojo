"""The anti-corruption layer: the legacy codes, padding and number formats stop here."""

import re
from collections.abc import Mapping

from models import LegacyDataError, Order, OrderStatus

STATUSES = {"A": OrderStatus.OPEN, "C": OrderStatus.CLOSED, "X": OrderStatus.CANCELLED}


def translate_order(record: Mapping[str, str]) -> Order:
    """The legacy record as an Order, or LegacyDataError."""
    code = _required(record, "STAT_CD")
    if code not in STATUSES:
        raise LegacyDataError(f"STAT_CD has an unknown code: {code}")
    amount = re.fullmatch(r"([0-9]{9})(-?)", record.get("AMT", ""))
    if amount is None:
        raise LegacyDataError(f"AMT is not nine digits of cents: {record.get('AMT')}")
    return Order(
        id=_required(record, "ORD_ID"),
        customer=_required(record, "CUST_NM"),
        status=STATUSES[code],
        total_cents=int(amount[2] + amount[1]),
    )


def _required(record: Mapping[str, str], field: str) -> str:
    value = record.get(field, "").strip()
    if not value:
        raise LegacyDataError(f"{field} is missing or blank")
    return value
