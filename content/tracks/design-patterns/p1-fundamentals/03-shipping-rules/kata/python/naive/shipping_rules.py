"""The built-in rules, each usable and testable on its own, and the factory that names them.

A rule is the strategy: a plain function that prices a parcel, or raises ValueError when it
cannot ship it."""

from collections.abc import Callable

from parcel import Parcel

type ShippingRule = Callable[[Parcel], int]


def standard(parcel: Parcel) -> int:
    price = 499 + max(0, _started_kilos(parcel.grams - 2000)) * 150
    if _abroad(parcel):
        price += 700
    return price + _fragile_surcharge(parcel)


def express(parcel: Parcel) -> int:
    price = 1299 + _started_kilos(parcel.grams) * 250
    if _abroad(parcel):
        price *= 2
    return price + _fragile_surcharge(parcel)


def pickup(parcel: Parcel) -> int:
    if parcel.grams > 10_000:
        raise ValueError("pickup points take parcels up to 10 kg")
    if _abroad(parcel):
        raise ValueError("pickup points exist only in PT")
    return 199


def freight(parcel: Parcel) -> int:
    if parcel.grams < 30_000:
        raise ValueError("freight starts at 30 kg")
    return 4500 + _started_kilos(parcel.grams) * 80


def built_in() -> dict[str, ShippingRule]:
    """The rules the shop offers today, by method name."""
    return {"standard": standard, "express": express, "pickup": pickup, "freight": freight}


def _started_kilos(grams: int) -> int:
    return 0 if grams <= 0 else (grams + 999) // 1000


def _abroad(parcel: Parcel) -> bool:
    return parcel.country != "PT"


def _fragile_surcharge(parcel: Parcel) -> int:
    return 300 if parcel.fragile else 0
