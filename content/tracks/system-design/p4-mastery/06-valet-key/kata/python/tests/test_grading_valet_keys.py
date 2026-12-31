import hashlib
import hmac
from datetime import timedelta

import pytest
from check import Check
from fake_clock import FakeClock
from permission import Permission
from valet_keys import ValetKeys

SECRET = b"0123456789abcdef0123456789abcdef"
READ, WRITE = Permission.READ, Permission.WRITE


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def keys(clock: FakeClock) -> ValetKeys:
    return ValetKeys(SECRET, clock)


def test_the_url_has_the_documented_shape_and_signature(keys, clock):
    url = keys.issue("photos/2026/a.jpg", READ, timedelta(minutes=5), 2048)
    exp = int(clock().timestamp()) + 300
    message = f"photos/2026/a.jpg\nread\n{exp}\n2048".encode()
    sig = hmac.new(SECRET, message, hashlib.sha256).hexdigest()
    assert url == f"/objects/photos/2026/a.jpg?perm=read&exp={exp}&max=2048&sig={sig}"


def test_any_change_to_the_signed_fields_breaks_the_signature(keys, clock):
    url = keys.issue("uploads/cat.jpg", READ, timedelta(minutes=10), 1000)
    assert keys.verify(url, READ, 0) == Check.OK
    exp = int(clock().timestamp()) + 600
    for old, new, needed in [
        ("uploads/cat.jpg", "uploads/dog.jpg", READ),
        ("perm=read", "perm=write", WRITE),
        (f"exp={exp}", f"exp={exp + 86_400}", READ),
        ("sig=", "sig=é", READ),
    ]:
        assert keys.verify(url.replace(old, new), needed, 0) == Check.BAD_SIGNATURE, new
    assert ValetKeys(b"f" * 32, clock).verify(url, READ, 0) == Check.BAD_SIGNATURE


def test_the_key_expires_at_its_second(keys, clock):
    url = keys.issue("a.txt", READ, timedelta(seconds=30), 10)
    clock.advance(seconds=29)
    assert keys.verify(url, READ, 1) == Check.OK
    clock.advance(seconds=1)
    assert keys.verify(url, READ, 1) == Check.EXPIRED


def test_permission_and_size_are_enforced_after_the_signature_and_expiry(keys, clock):
    url = keys.issue("in/report.pdf", WRITE, timedelta(minutes=1), 100)
    assert keys.verify(url, READ, 101) == Check.WRONG_PERMISSION
    assert keys.verify(url, WRITE, 100) == Check.OK
    assert keys.verify(url, WRITE, 101) == Check.TOO_LARGE
    clock.advance(minutes=2)
    assert keys.verify(url, READ, 101) == Check.EXPIRED


def test_the_parameters_may_come_in_any_order(keys):
    path, _, query = keys.issue("a.txt", READ, timedelta(minutes=1), 10).partition("?")
    shuffled = "&".join(reversed(query.split("&")))
    assert keys.verify(f"{path}?{shuffled}", READ, 0) == Check.OK


def test_urls_that_do_not_parse_are_malformed(keys):
    url = keys.issue("a.txt", READ, timedelta(minutes=1), 10)
    for bad in [
        "",
        url.replace("/objects/", "/files/"),
        url.partition("?")[0],
        url.replace("&max=10", ""),
        f"{url}&max=10",
        f"{url}&debug=1",
        url.replace("max=10", "max=ten"),
        url.replace("max=10", "max="),
        url.replace("perm=read", "perm=admin"),
        url.replace("/objects/a.txt", "/objects/../etc/passwd"),
    ]:
        assert keys.verify(bad, READ, 0) == Check.MALFORMED, bad


def test_issue_refuses_wide_or_long_lived_keys(keys):
    minute = timedelta(minutes=1)
    bad_keys = [
        "",
        "../secret",
        "a/../b",
        "/abs",
        "a//b",
        "a b",
        "a?b",
        "a&sig=x",
        "a\n",
        "a" * 257,
    ]
    for args in [
        ("a.txt", READ, timedelta(hours=1, seconds=1), 10),
        ("a.txt", READ, timedelta(0), 10),
        ("a.txt", READ, minute, 0),
        *((bad, READ, minute, 10) for bad in bad_keys),
    ]:
        with pytest.raises(ValueError):
            keys.issue(*args)
    assert keys.issue("a" * 256, READ, timedelta(hours=1), 10).startswith("/objects/aaa")


def test_the_secret_must_be_long(clock):
    with pytest.raises(ValueError):
        ValetKeys(bytes(31), clock)
