import pytest
from header import Header, checksum, forward, read


def simple_sum(data):
    data = data + b"\0" * (len(data) % 2)
    total = sum(data[i] * 256 + data[i + 1] for i in range(0, len(data), 2))
    # Adding with a carry on the right is the same as the rest after a division by 65535.
    rest = total % 65535 or (65535 if total else 0)
    return 65535 - rest


def packet(ttl=64, options=b"", body=b"hello", first=None, total=None, protocol=6):
    length = 20 + len(options)
    head = bytearray(20) + options
    head[0] = first if first is not None else 0x40 + length // 4
    head[2:4] = (total if total is not None else length + len(body)).to_bytes(2, "big")
    head[4:8] = b"\x12\x34\x40\x00"
    head[8], head[9] = ttl, protocol
    head[12:20] = bytes([10, 0, 0, 255, 203, 0, 113, 9])
    head[10:12] = simple_sum(bytes(head)).to_bytes(2, "big")
    return bytes(head) + body


@pytest.mark.parametrize("data", [b"", b"\0\0", b"\xff\xff", b"\x01", b"\x01\x02\x03", b"\xff" * 99, bytes(range(256)) * 300, b"\xff\xff\x00\x01"])
def test_the_checksum(data):
    assert checksum(data) == simple_sum(data)


def test_an_example_from_the_books():
    data = bytes.fromhex("45000073000040004011b861c0a80001c0a800c7")
    assert checksum(data) == 0
    assert checksum(data[:10] + b"\0\0" + data[12:]) == 0xB861


def test_reading():
    assert read(packet()) == Header(20, 25, 64, 6, "10.0.0.255", "203.0.113.9")
    assert read(packet(options=b"\1" * 8, protocol=1, body=b"")) == Header(28, 28, 64, 1, "10.0.0.255", "203.0.113.9")
    assert read(packet() + b"\0" * 10).total == 25


@pytest.mark.parametrize(
    "bad",
    [b"", packet()[:19], packet(first=0x65), packet(first=0x44), packet(first=0x4F), packet(total=19), packet(total=26), packet()[:24]],
)
def test_bad_packets(bad):
    with pytest.raises(ValueError):
        read(bad)
    with pytest.raises(ValueError):
        forward(bad)


def test_one_bit_is_enough():
    good = packet()
    for place in range(20 * 8):
        broken = bytearray(good)
        broken[place // 8] ^= 1 << place % 8
        with pytest.raises(ValueError):
            read(bytes(broken))


def test_a_router_changes_only_three_bytes():
    before = packet(options=b"\7" * 4, body=b"body")
    after = forward(before)
    assert read(after).ttl == 63
    assert [i for i in range(len(before)) if before[i] != after[i] and i not in (8, 10, 11)] == []
    assert after[24:] == b"body"


def test_the_end_of_the_way():
    assert forward(packet(ttl=1)) is None
    assert forward(packet(ttl=0)) is None
    hops, on_the_way = 0, packet(ttl=30)
    while on_the_way is not None:
        on_the_way = forward(on_the_way)
        hops += 1
    assert hops == 30
