from dataclasses import dataclass


@dataclass
class Customer:
    """Another aggregate: customers change for their own reasons."""

    id: str
    name: str
