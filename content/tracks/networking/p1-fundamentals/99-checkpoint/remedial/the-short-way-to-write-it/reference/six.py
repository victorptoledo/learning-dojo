import re

GROUP = re.compile(r"[0-9a-fA-F]{1,4}")
NUMBER = re.compile(r"0|[1-9][0-9]{0,2}")
MAC = re.compile(r"[0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5}")
HALF = 64
KINDS = [
    ("::1", 128, "loopback"),
    ("::", 128, "unspecified"),
    ("fe80::", 10, "link-local"),
    ("fc00::", 7, "private"),
    ("ff00::", 8, "multicast"),
    ("2001:db8::", 32, "documentation"),
    ("::ffff:0:0", 96, "ipv4"),
    ("2000::", 3, "global"),
]


def _ipv4_groups(text: str) -> list[int]:
    numbers = text.split(".")
    if len(numbers) != 4 or not all(NUMBER.fullmatch(number) and int(number) < 256 for number in numbers):
        raise ValueError(f"{text!r} is no IPv4 address")
    a, b, c, d = map(int, numbers)
    return [a * 256 + b, c * 256 + d]


def _groups(text: str, *, at_the_end: bool) -> list[int]:
    if not text:
        return []
    parts = text.split(":")
    tail = _ipv4_groups(parts.pop()) if at_the_end and "." in parts[-1] else []
    if not all(GROUP.fullmatch(part) for part in parts):
        raise ValueError(f"{text!r} has a bad group")
    return [int(part, 16) for part in parts] + tail


def parse(text: str) -> int:
    before, gap, after = text.partition("::")
    left = _groups(before, at_the_end=not gap)
    right = _groups(after, at_the_end=True)
    missing = 8 - len(left) - len(right)
    if missing < 1 if gap else missing != 0:
        raise ValueError(f"{text!r} has not 8 groups")
    value = 0
    for group in left + [0] * missing + right:
        value = value << 16 | group
    return value


def short(value: int) -> str:
    groups = [value >> shift & 0xFFFF for shift in range(112, -1, -16)]
    best_start, best_length = 0, 1
    start = 0
    for i, group in enumerate(groups):
        if group:
            start = i + 1
        elif i + 1 - start > best_length:
            best_start, best_length = start, i + 1 - start
    words = [f"{group:x}" for group in groups]
    if best_length == 1:
        return ":".join(words)
    return ":".join(words[:best_start]) + "::" + ":".join(words[best_start + best_length :])


def from_mac(prefix: str, mac: str) -> str:
    address, _, length = prefix.partition("/")
    network = parse(address)
    if length != "64" or network % 2**HALF:
        raise ValueError(f"{prefix!r} is no /64")
    if not MAC.fullmatch(mac):
        raise ValueError(f"{mac!r} is no MAC address")
    card = bytearray.fromhex(mac.replace(":", ""))
    card[0] ^= 0b10
    return short(network | int.from_bytes(card[:3] + b"\xff\xfe" + card[3:], "big"))


def kind(text: str) -> str:
    value = parse(text)
    for start, length, name in KINDS:
        if (value ^ parse(start)) >> (128 - length) == 0:
            return name
    return "reserved"
