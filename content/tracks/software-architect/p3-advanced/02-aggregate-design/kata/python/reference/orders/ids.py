from dataclasses import dataclass


@dataclass(frozen=True)
class OrderId:
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise ValueError("blank order id")


@dataclass(frozen=True)
class CustomerId:
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise ValueError("blank customer id")
