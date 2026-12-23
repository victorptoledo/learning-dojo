import pytest
from dnsd import lookup, parse_zone

TEXT = """
$TTL 1h
@       IN SOA ns1 admin.example.com. (
            2026120101 ; serial
            1d 2h 2w 5m )
        IN NS  ns1
        IN NS  ns2.example.net.
        IN MX  10 mail
        IN TXT "v=spf1 mx -all"
ns1        A   192.0.2.1
           AAAA 2001:db8::1
mail       A   192.0.2.25
www   300  A   192.0.2.80
      300  A   192.0.2.81
web        CNAME www
old        CNAME gone
out        CNAME www.example.org.
loop1      CNAME loop2
loop2      CNAME loop1
deep       CNAME host.lab
*.dev      A   192.0.2.90
           TXT "wildcard"
fixed.dev  A   192.0.2.91
a.b        A   192.0.2.92
*          MX  20 mail
lab        NS  ns.lab
           NS  ns1
ns.lab     A   192.0.2.53
x.y.lab    NS  ns1
"""


@pytest.fixture(scope="module")
def zone():
    return parse_zone(TEXT, "example.com")


def show(records):
    return [f"{r.name.removesuffix('.example.com')} {r.type} {r.value}" for r in records]


def ask(zone, name, kind="A"):
    r = lookup(zone, name, kind)
    return r.rcode, r.authoritative, show(r.answers), show(r.authority), show(r.additional)


SOA = "example.com SOA ns1.example.com admin.example.com 2026120101 86400 7200 1209600 300"
LAB = ["lab NS ns.lab.example.com", "lab NS ns1.example.com"]
LAB_GLUE = ["ns.lab A 192.0.2.53", "ns1 A 192.0.2.1", "ns1 AAAA 2001:db8::1"]


def test_a_name_with_records(zone):
    assert ask(zone, "WWW.Example.com.") == (
        "NOERROR", True, ["www A 192.0.2.80", "www A 192.0.2.81"], [], [],
    )  # fmt: skip


@pytest.mark.parametrize("name", ["example.org", "badexample.com", "com", ""])
def test_names_outside(zone, name):
    assert ask(zone, name) == ("REFUSED", False, [], [], [])


def test_no_such_type(zone):
    assert ask(zone, "www.example.com", "AAAA") == ("NOERROR", True, [], [SOA], [])


def test_no_such_name():
    text = TEXT.replace("*          MX  20 mail", "")
    assert ask(parse_zone(text, "example.com"), "no.example.com") == ("NXDOMAIN", True, [], [SOA], [])


def test_the_ttl_of_a_no(zone):
    assert lookup(zone, "www.example.com", "TXT").authority[0].ttl == 300
    low = parse_zone("$TTL 30\n@ SOA a b 1 1 1 1 90\n@ NS a", "example.com")
    assert lookup(low, "x.example.com", "A").authority[0].ttl == 30
    assert low.records["example.com"]["SOA"][0].ttl == 30


def test_an_alias_is_followed(zone):
    assert ask(zone, "web.example.com")[2] == [
        "web CNAME www.example.com", "www A 192.0.2.80", "www A 192.0.2.81",
    ]  # fmt: skip


def test_an_alias_when_asked_for_it(zone):
    assert ask(zone, "web.example.com", "CNAME") == (
        "NOERROR", True, ["web CNAME www.example.com"], [], [],
    )  # fmt: skip


def test_an_alias_to_a_name_without_the_type(zone):
    answer = ask(zone, "web.example.com", "TXT")
    assert answer == ("NOERROR", True, ["web CNAME www.example.com"], [SOA], [])


def test_an_alias_to_nothing():
    text = TEXT.replace("*          MX  20 mail", "")
    answer = ask(parse_zone(text, "example.com"), "old.example.com")
    assert answer == ("NXDOMAIN", True, ["old CNAME gone.example.com"], [SOA], [])


def test_an_alias_to_another_zone(zone):
    assert ask(zone, "out.example.com") == (
        "NOERROR", True, ["out CNAME www.example.org"], [], [],
    )  # fmt: skip


def test_aliases_in_a_circle_end(zone):
    rcode, _, answers, _, _ = ask(zone, "loop1.example.com")
    assert rcode == "NOERROR"
    assert answers == ["loop1 CNAME loop2.example.com", "loop2 CNAME loop1.example.com"]


@pytest.mark.parametrize("name", ["lab", "host.lab", "ns.lab", "a.x.y.lab", "x.y.lab"])
@pytest.mark.parametrize("kind", ["A", "NS"])
def test_a_referral(zone, name, kind):
    assert ask(zone, f"{name}.example.com", kind) == ("NOERROR", False, [], LAB, LAB_GLUE)


def test_an_alias_to_a_delegated_name(zone):
    assert ask(zone, "deep.example.com") == (
        "NOERROR", True, ["deep CNAME host.lab.example.com"], LAB, LAB_GLUE,
    )  # fmt: skip


def test_wildcards(zone):
    assert ask(zone, "x.dev.example.com")[2] == ["x.dev A 192.0.2.90"]
    assert ask(zone, "x.y.dev.example.com", "TXT")[2] == ["x.y.dev TXT wildcard"]
    assert ask(zone, "x.dev.example.com", "AAAA") == ("NOERROR", True, [], [SOA], [])
    assert ask(zone, "fixed.dev.example.com")[2] == ["fixed.dev A 192.0.2.91"]
    assert ask(zone, "fixed.dev.example.com", "TXT")[2] == []


def test_a_wildcard_does_not_reach_below_existing_names(zone):
    assert ask(zone, "x.www.example.com", "MX")[0] == "NXDOMAIN"
    assert ask(zone, "x.b.example.com", "MX")[0] == "NXDOMAIN"
    assert ask(zone, "x.fixed.dev.example.com")[0] == "NXDOMAIN"
    assert ask(zone, "any.thing.example.com", "MX")[2] == ["any.thing MX 20 mail.example.com"]


@pytest.mark.parametrize("name", ["b.example.com", "dev.example.com"])
def test_a_name_that_only_has_names_below(zone, name):
    assert ask(zone, name, "MX") == ("NOERROR", True, [], [SOA], [])


def test_additional_addresses(zone):
    assert ask(zone, "example.com", "MX")[4] == ["mail A 192.0.2.25"]
    assert ask(zone, "example.com", "NS")[4] == ["ns1 A 192.0.2.1", "ns1 AAAA 2001:db8::1"]


def test_the_zone_does_not_change(zone):
    before = repr(zone)
    for name in ("web", "deep", "x.dev", "lab", "www", "none.www"):
        for _ in range(2):
            lookup(zone, f"{name}.example.com", "A")
    assert repr(zone) == before
