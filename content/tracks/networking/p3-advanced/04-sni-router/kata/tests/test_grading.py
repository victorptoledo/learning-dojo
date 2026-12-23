import pytest
from hellogen import extension, hello, message, real, records

from clienthello import Hello, Incomplete, choose, parse


def test_a_real_hello_from_openssl():
    seen = parse(real("Shop.Example.com", alpn=["h2", "http/1.1"]))
    assert seen.sni == "shop.example.com"
    assert seen.alpn == ("h2", "http/1.1")
    assert 0x0304 in seen.versions and 0x0303 in seen.versions


def test_a_real_hello_without_a_name():
    assert parse(real(None)).sni is None


def test_no_extensions_at_all():
    assert parse(records(message(b""))) == Hello(None, (), (0x0303,))


def test_an_empty_extension_block():
    assert parse(records(message(b"\x00\x00"))) == Hello(None, (), (0x0303,))


def test_unknown_extensions_are_skipped():
    grease = extension(0x0A0A, b"\x00") + extension(35, b"")
    assert parse(hello(sni="x.org", before=grease)).sni == "x.org"


def test_every_prefix_is_incomplete():
    data = real("www.example.com", alpn=["h2"])
    for size in range(len(data)):
        with pytest.raises(Incomplete):
            parse(data[:size])
    assert parse(data + b"more").sni == "www.example.com", "what follows is not our business"


@pytest.mark.parametrize("size", [1, 3, 7, 100])
def test_a_hello_split_over_many_records(size):
    data = hello(sni="www.example.com", alpn=["h2"], record_size=size)
    assert parse(data).sni == "www.example.com"
    with pytest.raises(Incomplete):
        parse(data[:-1])


@pytest.mark.parametrize("data", [
    b"G", b"GET / HTTP/1.1\r\n", b"SSH-2.0-OpenSSH_10.0", b"\x16\x02", b"\x17\x03\x03",
    b"\x16\x03\x01\x00\x00", b"\x16\x03\x01\x40\x01", b"\x16\x03\x01\x00\x10\x02",
    b"\x16\x03\x01\x01\x00\x01\x01\x00\x01",
])
def test_wrong_from_the_first_bytes_that_show_it(data):
    with pytest.raises(ValueError):
        parse(data)


def test_a_second_record_of_another_type():
    good = hello(sni="www.example.com", record_size=50)
    with pytest.raises(ValueError):
        parse(good[:55] + b"\x15" + good[56:])


@pytest.mark.parametrize("extensions", [
    b"\x00\x09\x00\x00", b"\x00\x04\x00\x00\x00\x05",
    b"\x00\x08\x00\x00\x00\x04\x00\x09\x00\x00", b"\x00\x05\x00\x2b\x00\x01\x05",
])
def test_lengths_that_point_outside(extensions):
    with pytest.raises(ValueError):
        parse(records(message(extensions)))


def test_a_name_type_we_do_not_know():
    entry = b"\x07\x00\x01x" + b"\x00\x00\x05x.org"
    body = len(entry).to_bytes(2) + entry
    block = extension(0, body)
    assert parse(records(message(len(block).to_bytes(2) + block))).sni == "x.org"


ROUTES = {"example.com": "site", "*.Example.com": "apps", "api.example.com": "api"}


@pytest.mark.parametrize(("name", "expected"), [
    ("example.com", "site"), ("api.example.com", "api"), ("blog.example.com", "apps"),
    ("a.b.example.com", "default"), ("example.org", "default"), ("localhost", "default"), (None, "default"),
])
def test_choose(name, expected):
    assert choose(Hello(name, (), ()), ROUTES, "default") == expected


def test_no_default():
    assert choose(Hello("x.org", (), ()), ROUTES) is None
