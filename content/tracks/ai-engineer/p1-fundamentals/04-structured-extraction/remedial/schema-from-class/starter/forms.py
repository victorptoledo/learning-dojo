from typing import Any


def schema_of(cls: type) -> dict[str, Any]:
    raise NotImplementedError("todo")


def build[T](cls: type[T], data: Any) -> T:
    raise NotImplementedError("todo")
