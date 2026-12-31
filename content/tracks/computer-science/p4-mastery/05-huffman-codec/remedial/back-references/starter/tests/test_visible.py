from lz import compress, decompress


def test_banana():
    tokens = compress(b"banana")
    assert tokens == [98, 97, 110, (2, 3)]
    assert decompress(tokens) == b"banana"
