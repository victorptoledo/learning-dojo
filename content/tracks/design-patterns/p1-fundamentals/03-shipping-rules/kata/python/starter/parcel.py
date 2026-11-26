from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    """A parcel to ship: its weight in grams, the destination country code and whether it is
    fragile."""

    grams: int
    country: str
    fragile: bool = False

    def __post_init__(self) -> None:
        if self.grams <= 0:
            raise ValueError("a parcel weighs something")
