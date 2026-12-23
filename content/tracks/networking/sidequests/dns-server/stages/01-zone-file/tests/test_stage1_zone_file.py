from collections import Counter

import pytest
from dnsd import Record, parse_zone

SMALL = """\
$TTL 1h
@       IN SOA ns1 admin.example.com. (
            2026120101 ; serial
            1d 2h 2w 5m )
        IN NS  ns1
"""


def zone(extra="", origin="example.com"):
    return parse_zone(SMALL + extra, origin)


def values(z, name, kind):
    return [r.value for r in z.records[name][kind]]


def test_the_small_zone():
    z = zone()
    assert z.origin == "example.com"
    soa = "ns1.example.com admin.example.com 2026120101 86400 7200 1209600 300"
    assert z.records == {
        "example.com": {
            "SOA": [Record("example.com", 3600, "SOA", soa)],
            "NS": [Record("example.com", 3600, "NS", "ns1.example.com")],
        }
    }


@pytest.mark.parametrize("origin", ["example.com", "example.com.", "EXAMPLE.com."])
def test_the_origin_parameter(origin):
    assert zone(origin=origin).origin == "example.com"


def test_every_type():
    z = zone(
        "a A 192.0.2.7\n"
        "b AAAA 2001:DB8:0:0::7\n"
        "c CNAME A\n"
        "d MX 010 mail.example.net.\n"
        "e TXT \"one; two\" three \"\"\n"
        "f NS NS.Other.org.\n"
    )
    got = {name.split(".")[0]: r[0].value for name, t in z.records.items() for r in t.values()}
    assert {k: got[k] for k in "abcdef"} == {
        "a": "192.0.2.7",
        "b": "2001:db8::7",
        "c": "a.example.com",
        "d": "10 mail.example.net",
        "e": "one; twothree",
        "f": "ns.other.org",
    }


def test_ttl_and_class_in_any_order():
    lines = ["a A 1.1.1.1", "b 60 A 1.1.1.1", "c IN 2m A 1.1.1.1", "d 1W in a 1.1.1.1"]
    z = zone("\n".join(lines))
    ttls = [z.records[f"{n}.example.com"]["A"][0].ttl for n in "abcd"]
    assert ttls == [3600, 60, 120, 604800]


def test_the_name_of_the_line_before():
    z = zone("www A 192.0.2.1\n    A 192.0.2.2\n\n; comment\n\tAAAA ::1\n")
    assert values(z, "www.example.com", "A") == ["192.0.2.1", "192.0.2.2"]
    assert values(z, "www.example.com", "AAAA") == ["::1"]


def test_origin_and_ttl_change_from_there_on():
    z = zone("a A 1.1.1.1\n$TTL 5\n$ORIGIN lab\na A 1.1.1.2\n$ORIGIN x.example.com.\n@ A 1.1.1.3\n")
    assert z.records["a.example.com"]["A"][0].ttl == 3600
    assert z.records["a.lab.example.com"]["A"] == [Record("a.lab.example.com", 5, "A", "1.1.1.2")]
    assert values(z, "x.example.com", "A") == ["1.1.1.3"]


def test_origin_in_the_file():
    z = parse_zone("$ORIGIN Example.org.\n" + SMALL)
    assert z.origin == "example.org"


def test_repeated_records_are_dropped():
    z = zone("a A 1.1.1.1\na 60 A 1.1.1.1\na A 1.1.1.2\n")
    assert Counter(values(z, "a.example.com", "A")) == {"1.1.1.1": 1, "1.1.1.2": 1}


def test_wildcards_and_underscores():
    z = zone("* A 1.1.1.1\n_dmarc TXT v=DMARC1\n*.dev A 1.1.1.2\n")
    assert {"*.example.com", "_dmarc.example.com", "*.dev.example.com"} <= set(z.records)


@pytest.mark.parametrize(
    "line",
    [
        "a WHAT 1.1.1.1", "a", "$INCLUDE other", "$TTL", "$TTL 1x", "a A 1.1.1", "a A ::1",
        "a AAAA 1.1.1.1", "a A 1.1.1.1 2.2.2.2", "a A", "a MX mail", "a MX x mail", "a MX 70000 mail",
        "a TXT", "a 5q A 1.1.1.1", "a TXT \"open", "a A ( 1.1.1.1", "a A 1.1.1.1 )", "a..b A 1.1.1.1",
        "-a A 1.1.1.1", "a.*.b A 1.1.1.1", "a CNAME b!", "x" * 64 + " A 1.1.1.1",
        ".".join(["x" * 60] * 5) + " A 1.1.1.1", "a A (( 1.1.1.1 ))",
    ],
)  # fmt: skip
def test_errors_say_the_line(line):
    with pytest.raises(ValueError, match=r"^line 7: "):
        zone(f"ok A 1.1.1.1\n{line}\n")


def test_an_entry_of_several_lines_is_named_by_its_first():
    with pytest.raises(ValueError, match=r"^line 6: "):
        zone("a MX ( 10\n\n)\n")


def test_no_origin_no_ttl_and_no_name():
    with pytest.raises(ValueError, match=r"^line 2: "):
        parse_zone(SMALL)
    with pytest.raises(ValueError, match=r"^line 1: "):
        parse_zone("@ NS ns1", "example.com")
    with pytest.raises(ValueError, match=r"^line 1: "):
        parse_zone(" 60 NS ns1", "example.com")


@pytest.mark.parametrize(
    "text",
    [
        "",
        "; nothing\n",
        "@ 60 NS ns1\n",
        "@ 60 SOA ns1 admin 1 1 1 1 1\n",
        "@ 60 SOA ns1 admin 1 1 1 1 1\n@ 60 SOA ns1 admin 2 1 1 1 1\n@ 60 NS ns1\n",
        SMALL + "www.example.org. A 1.1.1.1\n",
        SMALL + "badexample.com. A 1.1.1.1\n",
        SMALL + "sub SOA ns1 admin 1 1 1 1 1\n",
        SMALL + "a CNAME b\na A 1.1.1.1\n",
        SMALL + "a CNAME b\na CNAME c\n",
        SMALL + "@ CNAME b\n",
    ],
)
def test_zones_that_make_no_sense(text):
    with pytest.raises(ValueError):
        parse_zone(text, "example.com")
