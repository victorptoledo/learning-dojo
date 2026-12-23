import pytest
from hellogen import hello, real

from clienthello import Hello, Incomplete, choose, parse


def test_a_hello_made_by_hand():
    assert parse(hello(sni="www.example.com", alpn=["h2"], versions=[0x0304])) == Hello(
        "www.example.com", ("h2",), (0x0304,)
    )


def test_half_a_hello():
    with pytest.raises(Incomplete):
        parse(real("www.example.com")[:40])


def test_exact_names():
    assert choose(Hello("a.example.com", (), ()), {"a.example.com": "blue"}) == "blue"
