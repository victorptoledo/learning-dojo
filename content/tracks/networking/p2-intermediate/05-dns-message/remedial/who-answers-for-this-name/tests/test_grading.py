import pytest
from zone import Answer, Record, Zone

TEXT = """
example.com NS ns1.example.com
example.com MX mail.example.com
example.com A 192.0.2.1
WWW.example.com CNAME web.example.com
web.example.com A 192.0.2.7
web.example.com A 192.0.2.8
a.b.example.com A 192.0.2.9
cdn.example.com CNAME edge.cdn.net
one.example.com CNAME two.example.com
two.example.com CNAME one.example.com
lost.example.com CNAME nothing.b.example.com
shop.example.com NS ns1.shop.com
shop.example.com NS ns2.shop.com
deep.shop.example.com NS ns9.shop.com
pay.example.com CNAME x.shop.example.com
*.dev.example.com A 10.0.0.1
*.dev.example.com TXT dev
api.dev.example.com A 10.0.0.2
*.alias.example.com CNAME web.example.com
"""


def zone(text=TEXT):
    return Zone("example.com", [Record(*line.split()) for line in text.strip().splitlines()])


def ask(name, type="A", source=None):
    answer = (source or zone()).answer(name, type)
    return answer.status, [f"{r.name} {r.type} {r.value}" for r in answer.records]


def test_what_is_there():
    assert ask("web.example.com") == ("NOERROR", ["web.example.com A 192.0.2.7", "web.example.com A 192.0.2.8"])
    assert ask("example.com", "NS") == ("NOERROR", ["example.com NS ns1.example.com"])
    assert ask("Example.COM", "mx") == ("NOERROR", ["example.com MX mail.example.com"])


def test_not_ours():
    for name in ("example.org", "notexample.com", "com", ""):
        assert ask(name) == ("REFUSED", [])


def test_a_name_in_the_middle_exists():
    assert ask("b.example.com") == ("NOERROR", [])
    assert ask("c.b.example.com") == ("NXDOMAIN", [])


def test_other_names_for_the_same():
    assert ask("www.example.com") == ("NOERROR", ["WWW.example.com CNAME web.example.com", "web.example.com A 192.0.2.7", "web.example.com A 192.0.2.8"])
    assert ask("www.example.com", "CNAME") == ("NOERROR", ["WWW.example.com CNAME web.example.com"])
    assert ask("www.example.com", "AAAA") == ("NOERROR", ["WWW.example.com CNAME web.example.com"])
    assert ask("cdn.example.com") == ("NOERROR", ["cdn.example.com CNAME edge.cdn.net"])
    assert ask("lost.example.com") == ("NOERROR", ["lost.example.com CNAME nothing.b.example.com"])
    assert ask("pay.example.com") == ("NOERROR", ["pay.example.com CNAME x.shop.example.com"])


def test_a_circle():
    assert ask("one.example.com") == ("NOERROR", ["one.example.com CNAME two.example.com", "two.example.com CNAME one.example.com"])


def test_it_belongs_to_somebody_else():
    servers = ["shop.example.com NS ns1.shop.com", "shop.example.com NS ns2.shop.com"]
    for name in ("shop.example.com", "x.shop.example.com", "y.deep.shop.example.com"):
        assert ask(name) == ("REFERRAL", servers)
    assert ask("shop.example.com", "MX") == ("REFERRAL", servers)


def test_wildcards():
    assert ask("ada.dev.example.com") == ("NOERROR", ["ada.dev.example.com A 10.0.0.1"])
    assert ask("x.ada.dev.example.com") == ("NOERROR", ["x.ada.dev.example.com A 10.0.0.1"])
    assert ask("ada.dev.example.com", "MX") == ("NOERROR", [])
    assert ask("api.dev.example.com", "TXT") == ("NOERROR", [])
    assert ask("x.api.dev.example.com") == ("NXDOMAIN", [])
    assert ask("dev.example.com") == ("NOERROR", [])
    assert ask("x.alias.example.com", "MX") == ("NOERROR", ["x.alias.example.com CNAME web.example.com"])


def test_a_wildcard_for_the_whole_zone():
    wild = zone("example.com NS ns.x.net\n*.example.com A 10.0.0.9\nmail.example.com MX m.x.net")
    assert ask("x.y.example.com", source=wild) == ("NOERROR", ["x.y.example.com A 10.0.0.9"])
    assert ask("mail.example.com", source=wild) == ("NOERROR", [])


@pytest.mark.parametrize(
    "text",
    ["example.org A 1.1.1.1", "badexample.com A 1.1.1.1", "a.example.com CNAME b.example.com\nA.example.com A 1.1.1.1", "a.example.com CNAME b.example.com\na.example.com CNAME c.example.com"],
)
def test_bad_zones(text):
    with pytest.raises(ValueError):
        zone(text)


def test_an_empty_zone():
    assert zone("example.com NS ns.x.net").answer("example.com", "A") == Answer("NOERROR")
