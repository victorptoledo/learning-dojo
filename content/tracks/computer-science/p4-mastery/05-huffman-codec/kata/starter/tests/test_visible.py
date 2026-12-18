from huffman import canonical_codes, decode, encode, frequencies


def test_frequencies_counts_bytes():
    assert frequencies(b"abca") == {97: 2, 98: 1, 99: 1}


def test_canonical_codes_for_three_symbols():
    assert canonical_codes({97: 1, 98: 2, 99: 2}) == {97: "0", 98: "10", 99: "11"}


def test_round_trip():
    assert decode(encode(b"hello, huffman")) == b"hello, huffman"
