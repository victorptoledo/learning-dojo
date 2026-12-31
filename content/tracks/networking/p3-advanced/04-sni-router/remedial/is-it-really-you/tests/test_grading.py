from dataclasses import replace

import pytest
from verify import Cert, check, days_left, matches

ROOT = Cert("Root", "Root", "k0", "k0", is_ca=True, not_after=9000)
TWO = Cert("Two", "Root", "k2", "k0", is_ca=True, not_after=5000)
ONE = Cert("One", "Two", "k1", "k2", is_ca=True, not_before=100, not_after=4000)
WEB = Cert("web", "One", "kw", "k1", names=("a.example.com", "*.b.example.com"), not_before=200, not_after=3000)
CHAIN = [WEB, ONE, TWO]


def ask(chain=CHAIN, host="a.example.com", now=1000, trusted=(ROOT,)):
    return check(list(chain), host, now, trusted)


@pytest.mark.parametrize(
    ("pattern", "host", "fits"),
    [
        ("example.com", "EXAMPLE.com.", True),
        ("Example.com", "example.com", True),
        ("example.com", "www.example.com", False),
        ("*.example.com", "WWW.example.com.", True),
        ("*.example.com", "example.com", False),
        ("*.example.com", ".example.com", False),
        ("*.example.com", "a.b.example.com", False),
        ("*.example.com", "wwwexample.com", False),
        ("w*.example.com", "www.example.com", False),
        ("w*.example.com", "w*.example.com", False),
        ("*.*.example.com", "a.b.example.com", False),
        ("a.*.com", "a.b.com", False),
        ("*.com", "example.com", False),
        ("*", "localhost", False),
        ("*.0.0.1", "127.0.0.1", False),
        ("127.0.0.1", "127.0.0.1", True),
    ],
)
def test_names(pattern, host, fits):
    assert matches(pattern, host) == fits


def test_good_chains():
    assert ask() == "ok"
    assert ask([WEB, TWO, ONE]) == "ok"
    assert ask([WEB, ONE, TWO, ROOT]) == "ok"
    assert ask([WEB, ONE], trusted=[TWO]) == "ok"
    assert ask([WEB], trusted=[WEB]) == "ok"
    assert ask([WEB, Cert("x", "y", "1", "2"), ONE, TWO], host="x.b.example.com") == "ok"


def test_the_subject_is_no_name():
    cert = replace(WEB, subject="c.example.com")
    assert ask([cert, ONE, TWO], host="c.example.com") == "wrong name"
    assert ask([]) == "no certificate"


def test_a_missing_part():
    assert ask([WEB, TWO]) == "unknown issuer: One"
    assert ask([WEB, ONE]) == "unknown issuer: Two"
    assert ask(trusted=[]) == "unknown issuer: Root"
    assert ask([WEB, replace(ONE, key="false"), TWO]) == "unknown issuer: One"


def test_signed_by_itself():
    own = Cert("me", "me", "k", "k", names=("a.example.com",))
    assert ask([own]) == "self-signed"
    assert ask([own, ONE, TWO]) == "self-signed"


def test_a_false_root():
    false = Cert("Root", "Root", "evil", "evil", is_ca=True)
    leaf = Cert("web", "Root", "kw", "evil", names=("a.example.com",))
    assert ask([leaf, false]) == "unknown issuer: Root"


def test_no_circles():
    a = Cert("a", "b", "ka", "kb", names=("a.example.com",), is_ca=True)
    b = Cert("b", "a", "kb", "ka", is_ca=True)
    assert ask([a, b]) == "unknown issuer: a"


def test_a_shop_is_no_ca():
    shop = replace(ONE, is_ca=False)
    assert ask([WEB, shop, TWO]) == "not a CA: One"
    assert ask([WEB, ONE], trusted=[replace(TWO, is_ca=False)]) == "not a CA: Two"


def test_time():
    assert [ask(now=now) for now in (200, 3000)] == ["ok", "ok"]
    assert ask(now=3001) == "expired: web"
    assert ask(now=199) == "not valid yet: web"
    assert ask([WEB, replace(ONE, not_after=900), TWO]) == "expired: One"
    assert ask(trusted=[replace(ROOT, not_after=999)]) == "expired: Root"
    assert ask([WEB, replace(ONE, is_ca=False, not_after=900), TWO]) == "not a CA: One"


def test_the_alarm():
    day = 86400
    chain = [replace(WEB, not_after=30 * day), replace(ONE, not_after=20 * day)]
    assert [days_left(chain, now) for now in (0, day - 1, 20 * day, 20 * day + 1)] == [20, 19, 0, -1]
    with pytest.raises(ValueError):
        days_left([], 0)
