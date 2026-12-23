"""IPv4 and MAC addresses as numbers. See README.md."""


def parse_ipv4(text: str) -> int:
    parts = text.split(".")
    if len(parts) != 4:
        raise ValueError(f"not an IPv4 address: {text!r}")
    value = 0
    for part in parts:
        if not (part.isascii() and part.isdigit()) or len(part) > 3 or (len(part) > 1 and part[0] == "0"):
            raise ValueError(f"not an IPv4 address: {text!r}")
        number = int(part)
        if number > 255:
            raise ValueError(f"not an IPv4 address: {text!r}")
        value = value << 8 | number
    return value


def format_ipv4(value: int) -> str:
    if not 0 <= value < 1 << 32:
        raise ValueError(f"not a 32-bit value: {value}")
    return ".".join(str(value >> shift & 0xFF) for shift in (24, 16, 8, 0))


def parse_mac(text: str) -> int:
    separator = "-" if "-" in text else ":"
    groups = text.split(separator)
    digits = "0123456789abcdefABCDEF"
    if len(groups) != 6 or any(len(g) != 2 or any(c not in digits for c in g) for g in groups):
        raise ValueError(f"not a MAC address: {text!r}")
    return int("".join(groups), 16)


def format_mac(value: int) -> str:
    if not 0 <= value < 1 << 48:
        raise ValueError(f"not a 48-bit value: {value}")
    text = f"{value:012x}"
    return ":".join(text[i:i + 2] for i in range(0, 12, 2))


BLOCKS = [
    ("255.255.255.255", 32, "broadcast"),
    ("127.0.0.0", 8, "loopback"),
    ("10.0.0.0", 8, "private"),
    ("172.16.0.0", 12, "private"),
    ("192.168.0.0", 16, "private"),
    ("169.254.0.0", 16, "link-local"),
    ("100.64.0.0", 10, "shared"),
    ("224.0.0.0", 4, "multicast"),
]


def kind(text: str) -> str:
    value = parse_ipv4(text)
    for network, prefix, name in BLOCKS:
        shift = 32 - prefix
        if value >> shift == parse_ipv4(network) >> shift:
            return name
    return "public"
