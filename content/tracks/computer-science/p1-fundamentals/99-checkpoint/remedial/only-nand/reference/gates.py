"""A small calculator that is made of NAND gates."""


def nand(a: int, b: int) -> int:
    """The only gate that you get for free."""
    return 0 if a == 1 and b == 1 else 1


def not_(a: int) -> int:
    return nand(a, a)


def and_(a: int, b: int) -> int:
    return not_(nand(a, b))


def or_(a: int, b: int) -> int:
    return nand(not_(a), not_(b))


def xor(a: int, b: int) -> int:
    both = nand(a, b)
    return nand(nand(a, both), nand(b, both))


def full_adder(a: int, b: int, carry: int) -> tuple[int, int]:
    half = xor(a, b)
    # The carry is (a and b) or (half and carry), and "or" of two "and"s is three NANDs.
    return xor(half, carry), nand(nand(a, b), nand(half, carry))


def add(a: list[int], b: list[int], carry: int = 0) -> tuple[list[int], int]:
    bits = []
    for x, y in zip(a, b, strict=True):
        bit, carry = full_adder(x, y, carry)
        bits.append(bit)
    return bits, carry


def subtract(a: list[int], b: list[int]) -> tuple[list[int], int]:
    bits, carry = add(a, [not_(bit) for bit in b], 1)
    return bits, not_(carry)


def mux(choice: int, a: int, b: int) -> int:
    return nand(nand(not_(choice), a), nand(choice, b))
