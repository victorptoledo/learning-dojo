from huffman import canonical_codes, code_lengths, decode, encode


def test_lengths_and_canonical_codes():
    frequencies = [0] * 256
    for letter, frequency in zip(b"abcd", (5, 2, 1, 1), strict=True):
        frequencies[letter] = frequency
    lengths = code_lengths(frequencies)
    assert [lengths[letter] for letter in b"abcd"] == [1, 2, 3, 3]
    codes = canonical_codes(lengths)
    assert [codes[letter] for letter in b"abcd"] == [0b0, 0b10, 0b110, 0b111]


def test_bits_are_packed_most_significant_first():
    archive = encode(bytes([0, 0, 1]))
    assert archive.bit_count == 3
    assert archive.bits == bytes([0b0010_0000])


def test_a_round_trip():
    text = "abracadabra, said the wizard 🧙".encode()
    assert decode(encode(text)) == text
