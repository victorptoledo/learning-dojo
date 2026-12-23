import struct
from ipaddress import ip_address

import pytest
from dnsd import answer, parse_zone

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
big        TXT ( "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" "yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy" )
many       MX  1 host1
           MX  2 host2
"""
TEXT += "\n".join(f"host{h} A 10.0.{h}.{i}" for h in (1, 2) for i in range(1, 16))
TEXT += "\n" + "\n".join(f"huge A 10.1.0.{i}" for i in range(1, 101))

NAMES = {1: "A", 2: "NS", 5: "CNAME", 6: "SOA", 15: "MX", 16: "TXT", 28: "AAAA", 41: "OPT"}


def query(name, rtype=1, ident=7, flags=0, size=None, rclass=1):
    labels = b"".join(bytes([len(x)]) + x.encode() for x in name.split(".") if x)
    out = struct.pack("!6H", ident, flags, 1, 0, 0, 0 if size is None else 1)
    out += labels + b"\0" + struct.pack("!HH", rtype, rclass)
    return out if size is None else out + b"\0" + struct.pack("!HHIH", 41, size, 0, 0)


def read_name(data, pos):
    labels, after = [], None
    while size := data[pos]:
        if size >= 0xC0:
            after, target = after or pos + 2, int.from_bytes(data[pos : pos + 2]) & 0x3FFF
            assert target < pos, "a pointer must go backwards"
            pos = target
            continue
        labels.append(data[pos + 1 : pos + 1 + size].decode())
        pos += 1 + size
    return ".".join(labels), after or pos + 1


def read(data):
    """(flags, question, [answers], [authority], [additional]); each record as text."""
    _, flags, questions, *counts = struct.unpack_from("!6H", data)
    pos, question = 12, None
    if questions:
        name, pos = read_name(data, 12)
        question = (name, *struct.unpack_from("!HH", data, pos))
        pos += 4
    sections = []
    for count in counts:
        section = []
        for _ in range(count):
            name, pos = read_name(data, pos)
            rtype, rclass, ttl, size = struct.unpack_from("!HHIH", data, pos)
            pos += 10
            section.append(f"{name} {ttl} {NAMES[rtype]} {read_value(data, pos, rtype, size)}".strip())
            assert rclass == (1232 if rtype == 41 else 1)
            pos += size
        sections.append(section)
    assert pos == len(data)
    return flags, question, *sections


def read_value(data, pos, rtype, size):
    end = pos + size
    if rtype in (1, 28):
        return str(ip_address(data[pos:end]))
    if rtype in (2, 5):
        name, after = read_name(data, pos)
    elif rtype == 15:
        name, after = read_name(data, pos + 2)
        name = f"{int.from_bytes(data[pos : pos + 2])} {name}"
    elif rtype == 6:
        first, after = read_name(data, pos)
        second, after = read_name(data, after)
        name, after = " ".join([first, second, *map(str, struct.unpack_from("!5I", data, after))]), after + 20
    else:
        name = ""
        while pos < end:
            name += data[pos + 1 : pos + 1 + data[pos]].decode()
            pos += 1 + data[pos]
        after = pos
    assert after == end
    return name


@pytest.fixture(scope="module")
def zones():
    other = "$TTL 60\n@ SOA ns admin 1 1 1 1 1\n@ NS ns\nwww A 198.51.100.1\n"
    return [
        parse_zone(TEXT, "example.com"),
        parse_zone(other, "sub.example.com"),
        parse_zone(other, "example.org"),
    ]


def test_an_answer_byte_by_byte(zones):
    data = answer(zones, query("mail.example.com", ident=0x1234, flags=0x0100))
    assert data.hex(" ") == (
        "12 34 85 00 00 01 00 01 00 00 00 00 "
        "04 6d 61 69 6c 07 65 78 61 6d 70 6c 65 03 63 6f 6d 00 00 01 00 01 "
        "c0 0c 00 01 00 01 00 00 0e 10 00 04 c0 00 02 19"
    )


def test_every_type_can_be_read_back(zones):
    ns = ["example.com 3600 NS ns1.example.com", "example.com 3600 NS ns2.example.net"]
    glue = ["ns1.example.com 3600 A 192.0.2.1", "ns1.example.com 3600 AAAA 2001:db8::1"]
    assert read(answer(zones, query("example.com", 2))) == (0x8400, ("example.com", 2, 1), ns, [], glue)
    mx = read(answer(zones, query("example.com", 15)))
    assert mx[2:] == (["example.com 3600 MX 10 mail.example.com"], [], ["mail.example.com 3600 A 192.0.2.25"])
    assert read(answer(zones, query("example.com", 16)))[2] == ["example.com 3600 TXT v=spf1 mx -all"]
    soa = "example.com 3600 SOA ns1.example.com admin.example.com 2026120101 86400 7200 1209600 300"
    assert read(answer(zones, query("example.com", 6)))[2] == [soa]
    assert read(answer(zones, query("web.example.com")))[2][0] == "web.example.com 3600 CNAME www.example.com"


def test_names_are_compressed(zones):
    data = answer(zones, query("example.com", 2))
    assert data.count(b"\x07example") == 2  # in the question, and in example.net
    assert data.count(b"\x03ns1") == 1
    assert len(data) == 12 + 17 + 18 + 29 + 16 + 28


def test_the_question_keeps_its_case(zones):
    flags, question, answers, *_ = read(answer(zones, query("wWw.eXample.COM")))
    assert question[0] == "wWw.eXample.COM"
    assert len(answers) == 2


def test_negative_answers(zones):
    flags, _, answers, authority, _ = read(answer(zones, query("x.www.example.com")))
    assert (flags, answers) == (0x8403, [])
    assert authority[0].startswith("example.com 300 SOA ")
    assert read(answer(zones, query("www.example.com", 65)))[0] == 0x8400


def test_a_referral_is_not_authoritative(zones):
    flags, _, answers, authority, additional = read(answer(zones, query("h.lab.example.com")))
    assert (flags, answers, len(authority), len(additional)) == (0x8000, [], 2, 3)


def test_the_longest_zone_answers(zones):
    assert read(answer(zones, query("www.sub.example.com")))[2] == ["www.sub.example.com 60 A 198.51.100.1"]
    assert read(answer(zones, query("www.example.org")))[2] == ["www.example.org 60 A 198.51.100.1"]


def test_refused_and_not_implemented(zones):
    question = ("www.example.net", 1, 1)
    assert read(answer(zones, query("www.example.net"))) == (0x8005, question, [], [], [])
    assert read(answer(zones, query("www.example.com", rclass=3)))[0] == 0x8005
    assert read(answer(zones, query("example.com", 255)))[0] == 0x8004
    assert read(answer(zones, query("example.com", 252)))[0] == 0x8004
    assert read(answer(zones, query("")))[0] == 0x8005


def test_edns_is_answered(zones):
    data = answer(zones, query("mail.example.com", size=4096))
    assert data.endswith(bytes.fromhex("00 0029 04d0 00000000 0000"))
    assert read(data)[4] == ["0 OPT"]
    assert read(answer(zones, query("www.example.net", size=4096)))[4] == ["0 OPT"]


def test_a_long_text_takes_several_strings(zones):
    data = answer(zones, query("big.example.com", 16), udp=False)
    assert read(data)[2] == ["big.example.com 3600 TXT " + "x" * 250 + "y" * 250]


@pytest.mark.parametrize(
    ("size", "udp", "truncated"),
    [(None, True, True), (100, True, True), (512, True, True), (1000, True, False), (None, False, False)],
)
def test_truncation(zones, size, udp, truncated):
    data = answer(zones, query("big.example.com", 16, size=size), udp=udp)
    flags, question, answers, authority, additional = read(data)
    assert bool(flags & 0x0200) is truncated
    assert bool(answers) is not truncated
    assert question[0] == "big.example.com"
    assert additional == ([] if size is None else ["0 OPT"])


def test_never_more_than_1232_over_udp(zones):
    flags, *_ = read(answer(zones, query("huge.example.com", size=65000)))
    assert flags & 0x0200
    assert len(read(answer(zones, query("huge.example.com"), udp=False))[2]) == 100


def test_additional_records_that_do_not_fit_are_left_out(zones):
    # 12 + 22 of header and question, 20 + 20 of MX, then 16 for each address
    flags, _, answers, _, additional = read(answer(zones, query("many.example.com", 15)))
    assert (flags & 0x0200, len(answers)) == (0, 2)
    size = len(answer(zones, query("many.example.com", 15)))
    assert 512 - 16 < size <= 512
    assert len(additional) == (size - 78) // 16
    with_edns = answer(zones, query("many.example.com", 15, size=512))
    assert 512 - 16 < len(with_edns) <= 512
    assert len(read(answer(zones, query("many.example.com", 15), udp=False))[4]) == 30


def test_silence(zones):
    good = query("www.example.com")
    assert answer(zones, b"") is None
    assert answer(zones, good[:11]) is None
    assert answer(zones, query("www.example.com", flags=0x8000)) is None


def test_other_opcodes(zones):
    data = answer(zones, query("www.example.com", ident=9, flags=0x2900))
    assert data == struct.pack("!6H", 9, 0xA904, 0, 0, 0, 0)


GOOD = query("www.example.com")
OPT = b"\0" + struct.pack("!HHIH", 41, 512, 0, 0)


@pytest.mark.parametrize(
    "data",
    [
        GOOD[:12],
        GOOD[:20],
        GOOD[:-1],
        GOOD[:4] + b"\0\0" + GOOD[6:],
        GOOD[:4] + b"\0\x02" + GOOD[6:],
        GOOD[:12] + b"\xc0\x0c" + GOOD[-4:],
        GOOD[:12] + b"\x03w.w\0" + GOOD[-4:],
        GOOD[:12] + b"\x02\xff\xfe\0" + GOOD[-4:],
        GOOD[:11] + b"\x01" + GOOD[12:],
        GOOD[:11] + b"\x01" + GOOD[12:] + OPT[:-1],
        GOOD[:11] + b"\x02" + GOOD[12:] + OPT * 2,
        GOOD[:11] + b"\x01" + GOOD[12:] + b"\x01a" + OPT,
        GOOD[:11] + b"\x01" + GOOD[12:] + OPT[:-1] + b"\x05abc",
    ],
)
def test_messages_with_a_wrong_format(zones, data):
    assert answer(zones, data) == struct.pack("!6H", 7, 0x8001, 0, 0, 0, 0)


def test_no_cut_or_changed_byte_makes_it_fail(zones):
    whole = query("web.example.com", size=600)
    for i in range(len(whole)):
        answer(zones, whole[:i])
        for value in (0, 1, 63, 64, 192, 255):
            answer(zones, whole[:i] + bytes([value]) + whole[i + 1 :])
