from typing import Any

Row = dict[str, Any]


def build(products: list[Row], shops: list[Row], reviews: list[Row], newest: int = 3) -> list[Row]:
    raise NotImplementedError("todo")


def add_review(document: Row, review: Row, newest: int = 3) -> Row:
    raise NotImplementedError("todo")


def renamed(documents: list[Row], shop: Row) -> list[str]:
    raise NotImplementedError("todo")
