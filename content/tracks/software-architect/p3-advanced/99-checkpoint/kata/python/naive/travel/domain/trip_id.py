from dataclasses import dataclass


@dataclass(frozen=True)
class TripId:
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise ValueError("a trip id is required")
