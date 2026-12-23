import pytest
from loglens import QueryError, compile_query, parse_line

RECORD = {
    "ts": "2026-12-01T10:00:00Z",
    "level": "error",
    "msg": "Payment failed: card declined",
    "route": "/pay",
    "ms": 251,
    "cached": False,
    "user": None,
    "http": {"status": 502, "peer": {"name": "acme"}},
    "a.b": "flat",
    "a": {"b": "nested"},
}


def matches(query, record=RECORD):
    return compile_query(query)(record)


def test_stage1_lines():
    assert parse_line('{"msg": "hi"}\n') == {"msg": "hi"}
    for bad in ["", "Traceback (most recent call last):", "[1, 2]", '"text"', "12", '{"msg": "cut']:
        assert parse_line(bad) is None


@pytest.mark.parametrize(
    "query",
    [
        "",
        "  ",
        "route=/pay",
        "route!=/health",
        "missing!=x",
        "ms=251",
        "ms>250",
        "ms>=251",
        "ms<251.5",
        "ms<=251",
        "cached=false",
        "http.status>=500",
        "http.peer.name=acme",
        "a.b=flat",
        "DECLINED",
        '"card declined"',
        'msg~"CARD declined"',
        "level>=warn",
        "level<fatal",
        "level=error",
        "-route=/health",
        "-level<warn",
        '-"card accepted"',
        "  level>=warn   http.status=502 -cached=true payment ",
    ],
)
def test_stage1_matches(query):
    assert matches(query) is True


@pytest.mark.parametrize(
    "query",
    [
        "route=/pa",
        "route=/PAY",
        "route!=/pay",
        "missing=x",
        "missing~x",
        "missing>0",
        "user=null",
        "ms>251",
        "route>5",
        "cached<1",
        "level>error",
        "-declined",
        "http.status.code=502",
        "level>=warn route=/health",
    ],
)
def test_stage1_does_not_match(query):
    assert matches(query) is False


def test_stage1_levels_in_any_case():
    assert matches("level>=WARN", {"level": "ERROR"})
    assert not matches("level>=warn", {"level": "strange"})


def test_stage1_a_record_without_msg_has_no_words():
    assert not matches("hello", {"text": "hello"})


@pytest.mark.parametrize("query", ['msg~"never closed', '"', "ms>fast", "level>=loud", "ms>"])
def test_stage1_errors_come_when_compiling(query):
    with pytest.raises(QueryError):
        compile_query(query)
