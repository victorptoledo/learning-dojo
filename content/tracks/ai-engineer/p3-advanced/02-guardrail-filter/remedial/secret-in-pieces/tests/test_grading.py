import asyncio
import random

import pytest
from stream_filter import StreamFilter, filtered


def run(secrets, *pieces):
    stream = StreamFilter(secrets)
    return [stream.feed(piece) for piece in pieces] + [stream.close()]


def test_a_false_alarm():
    assert run(["secret"], "a sec", "ond ", "secre") == ["a ", "second ", "", "secre"]


def test_only_what_is_necessary():
    assert run(["aab"], "aaa", "a", "b!") == ["a", "a", "[hidden]!", ""]
    assert run(["abc"], "xyz") == ["xyz", ""]


def test_the_longest_wins():
    assert run(["abc", "abcdef"], "abc", "def") == ["", "[hidden]", ""]
    assert run(["abc", "abcdef"], "abcd", "x") == ["", "[hidden]dx", ""]
    assert run(["abc", "abcdef"], "abc") == ["", "[hidden]"]
    assert run(["bcd", "ab"], "abcd") == ["[hidden]cd", ""]


def test_capital_letters():
    stream = StreamFilter(["Pass-Word"])
    assert stream.feed("My PASS-word is İ") + stream.close() == "My [hidden] is İ"
    assert stream.found == 1


def test_one_behind_the_other():
    assert "".join(run(["aba"], "ababa aba")) == "[hidden]ba [hidden]"
    stream = StreamFilter(["hidden"])
    assert stream.feed("hidden") + stream.close() == "[hidden]"
    assert stream.found == 1


def test_the_cuts_do_not_matter():
    rng = random.Random(3)
    secrets = ["ab", "abba", "bab", "ccca"]
    for _ in range(300):
        text = "".join(rng.choice("abc") for _ in range(20))
        whole = "".join(run(secrets, text))
        pieces, rest = [], text
        while rest:
            size = rng.randint(0, 4)
            pieces.append(rest[:size])
            rest = rest[size:]
        assert "".join(run(secrets, *pieces)) == whole, (text, pieces)
        assert "".join(run(secrets, *text)) == whole


def test_wrong_use():
    for secrets in ([], [""], ["a", ""]):
        with pytest.raises(ValueError):
            StreamFilter(secrets)
    stream = StreamFilter(["x"])
    stream.close()
    with pytest.raises(RuntimeError):
        stream.feed("a")


def test_a_stream_around_a_stream():
    async def model():
        for piece in ["Hi ", "", "to", "p ", "secret", "to"]:
            yield piece

    async def collect():
        return [piece async for piece in filtered(model(), ["top secret"])]

    assert asyncio.run(collect()) == ["Hi ", "[hidden]", "to"]
