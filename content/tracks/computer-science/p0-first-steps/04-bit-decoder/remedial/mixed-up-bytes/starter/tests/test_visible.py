from mixed import read_uint, swap


def test_the_temperature():
    assert read_uint(b"\x00\x15", "big") == 21
    assert read_uint(b"\x00\x15", "little") == 5376
    assert swap(21, 2) == 5376
