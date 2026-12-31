"""A small calculator that is made of NAND gates."""


def nand(a: int, b: int) -> int:
    """The only gate that you get for free."""
    return 0 if a == 1 and b == 1 else 1


def not_(a: int) -> int:
    raise NotImplementedError("todo not_")


def and_(a: int, b: int) -> int:
    raise NotImplementedError("todo and_")


def or_(a: int, b: int) -> int:
    raise NotImplementedError("todo or_")


def xor(a: int, b: int) -> int:
    raise NotImplementedError("todo xor")


def full_adder(a: int, b: int, carry: int) -> tuple[int, int]:
    raise NotImplementedError("todo full_adder")


def add(a: list[int], b: list[int], carry: int = 0) -> tuple[list[int], int]:
    raise NotImplementedError("todo add")


def subtract(a: list[int], b: list[int]) -> tuple[list[int], int]:
    raise NotImplementedError("todo subtract")


def mux(choice: int, a: int, b: int) -> int:
    raise NotImplementedError("todo mux")
