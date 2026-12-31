"""Numbers and their bytes, in both orders."""


def read_uint(data: bytes, order: str) -> int:
    raise NotImplementedError("todo read_uint")


def write_uint(number: int, size: int, order: str) -> bytes:
    raise NotImplementedError("todo write_uint")


def swap(number: int, size: int) -> int:
    raise NotImplementedError("todo swap")


def dump(data: bytes) -> str:
    raise NotImplementedError("todo dump")


def parse(data: bytes) -> dict:
    raise NotImplementedError("todo parse")
