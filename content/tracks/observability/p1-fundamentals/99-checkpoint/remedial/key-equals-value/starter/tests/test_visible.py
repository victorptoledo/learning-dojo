from logfmt import count_by, parse, write

LINES = [
    'level=error reason=timeout msg="could not pay" ms=1500',
    "level=error reason=no-money ms=20",
    "level=error reason=timeout ms=1700",
    "level=info ms=5",
]


def test_there_and_back():
    line = write({"level": "error", "msg": "could not pay", "ms": 1500, "retry": True})
    assert line == 'level=error msg="could not pay" ms=1500 retry=true'
    assert parse(line)["msg"] == "could not pay"


def test_by_reason():
    assert count_by(LINES, "level=error", "reason") == {"timeout": 2, "no-money": 1}
