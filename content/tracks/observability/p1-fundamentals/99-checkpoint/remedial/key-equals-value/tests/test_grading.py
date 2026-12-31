import random

import pytest
from logfmt import count_by, find, parse, write


@pytest.mark.parametrize(
    ("value", "text"),
    [("a", "a"), ("", '""'), ("a b", '"a b"'), ("a=b", '"a=b"'), ('say "x"', r'"say \"x\""'), ("c:\\x", r'"c:\\x"'), ("a\nb\tc\r", r'"a\nb\tc\r"'), (5, "5"), (2.5, "2.5"), (True, "true"), (False, "false"), (None, "null"), (0, "0"), (1, "1"), ("ü,;", "ü,;")],
)
def test_writing_a_value(value, text):
    assert write({"k": value}) == f"k={text}"


@pytest.mark.parametrize("key", ["", "a b", "a=b", 'a"', "a\n", "ü"])
def test_bad_keys(key):
    with pytest.raises(ValueError):
        write({key: 1})


def test_a_stranger_cannot_write_a_second_line():
    line = write({"user": 'eve\nlevel=info msg="all is well"'})
    assert "\n" not in line
    assert parse(line) == {"user": 'eve\nlevel=info msg="all is well"'}


def test_there_and_back():
    rng = random.Random(8)
    for _ in range(300):
        fields = {f"k{i}": "".join(rng.choice('ab ="\\\n\r\tnt') for _ in range(rng.randrange(6))) for i in range(3)}
        assert parse(write(fields)) == fields
    assert write({}) == ""
    assert parse("") == {}


def test_reading():
    assert parse("  a=1   b  c= url=/x?y=1&z=2 a.b-c_d=5\n") == {"a": "1", "b": "true", "c": "", "url": "/x?y=1&z=2", "a.b-c_d": "5"}
    assert parse("a=1 a=2") == {"a": "2"}
    assert parse(r'a="x \"y\" \\n"') == {"a": 'x "y" \\n'}


@pytest.mark.parametrize("line", ['a="b', 'a=b"c"', 'a="b"c', "=5", "a b!c", "ü=1", '"a"=1', 'a="b\\"'])
def test_no_logfmt(line):
    with pytest.raises(ValueError):
        parse(line)


LINES = ["n=1 ms=5 msg=Timeout", "", "Traceback (most recent call last):", "n=2 ms=50", 'n=3 ms=fast msg="a time out"', "n=4 ms=500.5 msg=ok", "n=5"]


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("", "12345"),
        ("ms=5", "1"),
        ("ms!=5", "2345"),
        ("ms>5", "24"),
        ("ms>=5 ms<500", "12"),
        ("ms<=50", "12"),
        ("msg~TIME", "13"),
        ('msg~"time o"', "3"),
        ("msg~", "134"),
        ("n>1 msg!=ok", "235"),
        ("x>1", ""),
    ],
)
def test_searching(query, expected):
    assert "".join(event["n"] for event in find(LINES, query)) == expected


@pytest.mark.parametrize("query", ["ms", "ms>5 and", "=5", 'a="b', "ms = 5"])
def test_bad_queries(query):
    with pytest.raises(ValueError):
        find(LINES, query)


def test_counting():
    lines = ["r=b", "r=a", "r=c", "r=c", "x=1", "r=d no"]
    assert list(count_by(lines, "no!=true", "r").items()) == [("c", 2), ("a", 1), ("b", 1)]
