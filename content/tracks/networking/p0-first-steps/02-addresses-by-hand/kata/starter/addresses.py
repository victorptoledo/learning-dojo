"""IPv4 and MAC addresses as numbers. See README.md."""


def parse_ipv4(text: str) -> int:
    raise NotImplementedError("todo: turn four decimal numbers into one 32-bit number")


def format_ipv4(value: int) -> str:
    raise NotImplementedError("todo: write a 32-bit number as four decimal numbers")


def parse_mac(text: str) -> int:
    raise NotImplementedError("todo: turn six pairs of hexadecimal digits into one 48-bit number")


def format_mac(value: int) -> str:
    raise NotImplementedError("todo: write a 48-bit number as lower-case pairs with colons")


def kind(text: str) -> str:
    raise NotImplementedError("todo: say which special block the address is in, or public")
