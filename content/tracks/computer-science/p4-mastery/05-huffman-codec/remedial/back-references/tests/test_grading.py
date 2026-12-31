import random

import pytest

from lz import compress, decompress, size


def test_a_copy_can_read_what_it_writes():
    assert decompress([97, (1, 4)]) == b"aaaaa"
    assert decompress([97, 98, (2, 5)]) == b"abababa"
    assert decompress([97, 98, 99, (3, 2), 100]) == b"abcabd"
    assert decompress([]) == b""


def test_pointers_to_nowhere():
    for tokens in ([(1, 3)], [97, (2, 3)], [97, (0, 3)], [97, (-1, 3)], [97, (1, 0)]):
        with pytest.raises(ValueError):
            decompress(tokens)


def test_the_longest_match_and_then_the_nearest():
    assert compress(b"abcd+abc.abcd") == [*b"abcd+", (5, 3), 46, (9, 4)]
    assert compress(b"abc-abc+abc") == [*b"abc-", (4, 3), 43, (4, 3)]
    assert compress(b"abab") == list(b"abab"), "two bytes are too short"
    assert compress(b"aaaa") == [97, (1, 3)]


def test_the_window_and_the_longest_length():
    assert compress(b"abc--abc", window=5) == [*b"abc--", (5, 3)]
    assert compress(b"abc--abc", window=4) == list(b"abc--abc")
    assert compress(b"a" * 300) == [97, (1, 255), (1, 44)]


def test_the_size_in_a_file():
    assert size([]) == 0
    assert size([1]) == 2
    assert size([1, (1, 3)]) == 5
    assert size([1] * 8) == 9
    assert size([1] * 9) == 11


def test_text_gets_smaller_and_noise_does_not():
    text = b"the cat sat on the mat, and the dog sat on the cat. " * 4
    assert size(compress(text)) < len(text) / 3
    noise = random.Random(1).randbytes(500)
    assert size(compress(noise)) > len(noise)


def test_there_and_back():
    rng = random.Random(4)
    for _ in range(150):
        data = bytes(rng.choice(b"ab c") for _ in range(rng.randint(0, 120)))
        window = rng.choice([1, 5, 40, 4096])
        tokens = compress(data, window)
        assert decompress(tokens) == data
        for token in tokens:
            assert isinstance(token, int) or (token[0] <= window and 3 <= token[1] <= 255)
