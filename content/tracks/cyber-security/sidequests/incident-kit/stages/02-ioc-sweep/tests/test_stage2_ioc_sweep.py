"""Stage 2 contract: load indicators of compromise and sweep logs and files for them."""

import pytest

from incident import affected_hosts, classify, defang, load_iocs, refang, sweep

HASH = "a" * 64


def test_refang_and_defang():
    assert refang("hxxps://evil[.]example[.]com/x") == "https://evil.example.com/x"
    assert refang("HXXP://1(.)2(.)3(.)4[:]8080") == "http://1.2.3.4:8080"
    assert refang("bad[at]mail[.]net") == "bad@mail.net"
    assert defang("http://evil.example.com") == "hxxp://evil[.]example[.]com"


@pytest.mark.parametrize(
    ("value", "kind"),
    [
        (HASH, "sha256"),
        ("d41d8cd98f00b204e9800998ecf8427e", "md5"),
        ("203.0.113.7", "ip"),
        ("198.51.100.0/24", "cidr"),
        ("2001:db8::1", "ip"),
        ("https://cdn.evil.example/payload.js", "url"),
        ("evil.example", "domain"),
    ],
)
def test_classify(value, kind):
    assert classify(value) == kind


def test_classify_refuses_junk():
    with pytest.raises(ValueError):
        classify("not an indicator")


def test_load_iocs():
    lines = [
        "# campaign 42",
        "EVIL[.]example",
        "203.0.113[.]7   # c2",
        "198.51.100.0/24",
        "hxxps://cdn.evil[.]example/payload.js",
        "",
        HASH.upper(),
    ]
    assert load_iocs(lines) == {
        "domain": {"evil.example"},
        "ip": {"203.0.113.7"},
        "cidr": {"198.51.100.0/24"},
        "url": {"https://cdn.evil.example/payload.js"},
        "sha256": {HASH},
    }


ARTIFACTS = {
    "dns": [
        {"time": "10:01", "host": "ws-07", "query": "cdn.EVIL.example."},
        {"time": "10:02", "host": "ws-03", "query": "notevil.example"},
        {"time": "10:00", "host": "ws-02", "query": "evil.example"},
    ],
    "net": [
        {"time": "10:03", "host": "ws-07", "dst": "203.0.113.7"},
        {"time": "10:04", "host": "srv-01", "dst": "198.51.100.200"},
        {"time": "10:05", "host": "srv-02", "dst": "8.8.8.8"},
    ],
    "proxy": [
        {"time": "10:01", "host": "ws-07", "url": "HTTPS://CDN.EVIL.EXAMPLE/payload.js"}
    ],
    "files": [
        {"time": "10:06", "host": "ws-07", "path": "C:/Users/x/a.exe", "sha256": HASH},
        {"time": "10:06", "host": "ws-09", "path": "C:/tmp/b.exe", "sha256": "b" * 64},
    ],
}


def test_sweep_finds_every_hit_in_time_order():
    iocs = load_iocs(
        [
            "evil.example",
            "203.0.113.7",
            "198.51.100.0/24",
            "https://cdn.evil.example/payload.js",
            HASH,
        ]
    )
    hits = sweep(iocs, ARTIFACTS)
    assert [(h["time"], h["host"], h["type"], h["artifact"]) for h in hits] == [
        ("10:00", "ws-02", "domain", "dns"),
        ("10:01", "ws-07", "domain", "dns"),
        ("10:01", "ws-07", "url", "proxy"),
        ("10:03", "ws-07", "ip", "net"),
        ("10:04", "srv-01", "cidr", "net"),
        ("10:06", "ws-07", "sha256", "files"),
    ]
    assert hits[1]["ioc"] == "evil.example"
    assert hits[4]["ioc"] == "198.51.100.0/24"
    assert affected_hosts(hits) == ["srv-01", "ws-02", "ws-07"]


def test_no_indicators_no_hits():
    assert sweep({}, ARTIFACTS) == []
