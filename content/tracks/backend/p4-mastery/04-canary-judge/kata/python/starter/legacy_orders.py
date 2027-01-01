"""The anti-corruption layer: the legacy codes, padding and number formats stop here."""

from collections.abc import Mapping

from models import Order


def translate_order(record: Mapping[str, str]) -> Order:
    """The legacy record as an Order, or LegacyDataError."""
    raise NotImplementedError("todo translate each field, and name the one that is wrong")
