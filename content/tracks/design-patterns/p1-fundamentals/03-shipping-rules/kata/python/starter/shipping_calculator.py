from parcel import Parcel


class ShippingCalculator:
    """Prices a parcel for a shipping method. Every new carrier means another branch here, and
    the rules of one method cannot be used or tested on their own."""

    def quote_cents(self, method: str | None, parcel: Parcel) -> int:
        if method is None:
            raise ValueError("unknown shipping method: None")
        if method == "standard":
            price = 499
            if parcel.grams > 2000:
                extra_kilos = (parcel.grams - 2000 + 999) // 1000
                price += extra_kilos * 150
            if parcel.country != "PT":
                price += 700
            if parcel.fragile:
                price += 300
            return price
        elif method == "express":
            kilos = (parcel.grams + 999) // 1000
            price = 1299 + kilos * 250
            if parcel.country != "PT":
                price = price * 2
            if parcel.fragile:
                price += 300
            return price
        elif method == "pickup":
            if parcel.grams > 10_000:
                raise ValueError("pickup points take parcels up to 10 kg")
            if parcel.country != "PT":
                raise ValueError("pickup points exist only in PT")
            return 199
        elif method == "freight":
            if parcel.grams < 30_000:
                raise ValueError("freight starts at 30 kg")
            kilos = (parcel.grams + 999) // 1000
            return 4500 + kilos * 80
        raise ValueError(f"unknown shipping method: {method}")
