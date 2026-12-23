import asyncio
import contextlib
from ipaddress import ip_address

import pytest
from egress import DENIED, NO_HOST, OK, REFUSED, Policy, Proxy, parse_rules


def run(coroutine):
    return asyncio.run(asyncio.wait_for(coroutine, 20))


def request(host, port, command=1):
    raw = host.encode()
    return bytes([5, command, 0, 3, len(raw)]) + raw + port.to_bytes(2)


async def read_reply(reader):
    head = await reader.readexactly(4)
    size = {1: 4, 4: 16}[head[3]]
    address = str(ip_address(await reader.readexactly(size)))
    return head[1], address, int.from_bytes(await reader.readexactly(2))


RULES = """
# the packages
allow registry.npmjs.org 443
deny  secret.example.com *      # nobody
allow *.Example.com      443
allow 192.0.2.0/24       8000-8100  user=ci
allow 198.51.100.7       22
allow 2001:db8::/32      *
deny  *                  25
allow *                  1000-2000  user=root
"""


@pytest.mark.parametrize(
    ("user", "host", "port", "expected"),
    [
        (None, "registry.npmjs.org", 443, True),
        (None, "registry.npmjs.org", 80, False),
        (None, "evil.registry.npmjs.org", 443, False),
        (None, "a.example.com", 443, True),
        (None, "a.b.example.com", 443, True),
        (None, "example.com", 443, False),
        (None, "badexample.com", 443, False),
        (None, "secret.example.com", 443, False),
        ("ci", "192.0.2.9", 8000, True),
        ("ci", "192.0.2.9", 8100, True),
        ("ci", "192.0.2.9", 8101, False),
        ("root", "192.0.2.9", 8000, False),
        (None, "192.0.2.9", 8000, False),
        ("ci", "::ffff:192.0.2.9", 8000, True),
        (None, "198.51.100.7", 22, True),
        (None, "198.51.100.8", 22, False),
        (None, "2001:db8::5", 1, True),
        ("root", "anything.net", 1500, True),
        ("root", "anything.net", 25, False),
        ("ci", "anything.net", 1500, False),
    ],
)
def test_rules(user, host, port, expected):
    assert Policy(parse_rules(RULES)).allows(user, host, port) is expected


def test_no_rules_is_no():
    assert Policy([]).allows("root", "example.com", 443) is False
    assert parse_rules("\n# nothing\n") == []


@pytest.mark.parametrize(
    "line",
    [
        "permit a 1", "allow", "allow a", "allow a b", "allow a 1-", "allow a -1", "allow a 9-1",
        "allow a 70000", "allow a 1 root", "allow a 1 user=", "allow a 1 user=x y", "allow a..b 1",
        "allow *a.com 1", "allow a.*.com 1", "allow 10.0.0.1/8 1", "allow 10.0.0.0/33 1",
    ],
)  # fmt: skip
def test_bad_rules(line):
    with pytest.raises(ValueError, match=r"^line 3: "):
        parse_rules(f"allow a 1\n\n{line}\n")


@pytest.mark.parametrize(
    ("address", "expected"),
    [
        ("9.9.9.9", True), ("2620:fe::fe", True), ("::ffff:9.9.9.9", True),
        ("127.0.0.1", False), ("10.1.2.3", False), ("192.168.0.1", False), ("169.254.169.254", False),
        ("100.64.0.1", False), ("0.0.0.0", False), ("224.0.0.251", False), ("255.255.255.255", False),
        ("::1", False), ("fe80::1", False), ("fd00::1", False), ("ff0e::1", False),
        ("::ffff:127.0.0.1", False), ("::ffff:10.0.0.1", False),
        ("10.20.1.1", True), ("::ffff:10.20.1.1", True), ("fd77::9", True),
    ],
)  # fmt: skip
def test_safe_addresses(address, expected):
    policy = Policy([], private=["10.20.0.0/16", "fd77::/16"])
    assert policy.safe(address) is expected


def test_authenticate():
    policy = Policy([], users={"ci": "secret", "é": "ü"})
    assert policy.authenticate("ci", "secret") is True
    assert policy.authenticate("é", "ü") is True
    assert policy.authenticate("ci", "Secret") is False
    assert policy.authenticate("nobody", "") is False
    assert policy.authenticate("nobody", "secret") is False


class World:
    """An echo server on 127.0.0.1 and names that resolve to what the test says."""

    def __init__(self, names):
        self.names, self.asked = names, []

    async def resolve(self, host, _port):
        self.asked.append(host)
        answers = self.names[host]
        if answers and isinstance(answers[0], list):
            answers = answers.pop(0)
        if answers is None:
            raise OSError("no such name")
        return answers


@contextlib.asynccontextmanager
async def running(names=None, rules="allow * *", users=None, private=("127.0.0.1/32",), at="127.0.0.1"):
    async def echo(reader, writer):
        while data := await reader.read(65536):
            writer.write(data)
        writer.close()

    world = World(names or {})
    server = await asyncio.start_server(echo, at, 0)
    policy = Policy(parse_rules(rules), users, private)
    proxy = Proxy(policy=policy, resolve=world.resolve if names else None, connect_timeout=2)
    await proxy.start()
    try:
        yield proxy, world, server.sockets[0].getsockname()[1]
    finally:
        await proxy.stop()
        server.close()


async def ask(proxy, host, port):
    """The code of the reply; after an OK, the echo must work."""
    reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
    writer.write(bytes([5, 1, 0]) + request(host, port))
    assert await reader.readexactly(2) == bytes([5, 0])
    code = (await read_reply(reader))[0]
    if code == OK:
        writer.write(b"hello")
        assert await reader.readexactly(5) == b"hello"
    writer.close()
    return code


def test_an_allowed_name():
    async def scenario():
        async with running({"api.lan": ["127.0.0.1"]}, "allow api.lan *") as (proxy, world, port):
            assert await ask(proxy, "API.lan.", port) == OK
            assert world.asked == ["api.lan"]

    run(scenario())


def test_a_denied_name_is_not_even_resolved():
    async def scenario():
        async with running({"api.lan": ["127.0.0.1"]}, "allow api.lan 1") as (proxy, world, port):
            assert await ask(proxy, "api.lan", port) == DENIED
            assert await ask(proxy, "other.lan", 1) == DENIED
            assert world.asked == []

    run(scenario())


def test_an_allowed_name_that_points_inside():
    async def scenario():
        names = {"evil.com": ["127.0.0.1", "::1", "169.254.169.254"], "empty.com": []}
        async with running(names, private=()) as (proxy, _, port):
            assert await ask(proxy, "evil.com", port) == DENIED
            assert await ask(proxy, "empty.com", port) == DENIED

    run(scenario())


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost", "2130706433", "127.1", "0x7f.0.0.1"])
def test_the_many_ways_to_write_loopback(host):
    async def scenario():
        async with running(private=()) as (proxy, _, port):
            assert await ask(proxy, host, port) == DENIED

    run(scenario())


def test_the_name_is_resolved_only_once():
    async def scenario():
        names = {"evil.com": [["127.0.0.3"], ["127.0.0.1"], ["127.0.0.1"]]}
        async with running(names, private=["127.0.0.3/32"]) as (proxy, world, port):
            assert await ask(proxy, "evil.com", port) == REFUSED  # nobody listens on 127.0.0.3
            assert world.asked == ["evil.com"]

    run(scenario())


def test_unsafe_addresses_are_skipped_and_the_others_tried_in_order():
    async def scenario():
        names = {"api.lan": ["127.0.0.1", "127.0.0.3", "127.0.0.2"]}
        private = ["127.0.0.2/31"]
        async with running(names, private=private, at="127.0.0.2") as (proxy, _, port):
            assert await ask(proxy, "api.lan", port) == OK

    run(scenario())


def test_a_name_that_does_not_resolve():
    async def scenario():
        async with running({"gone.com": None}) as (proxy, _, port):
            assert await ask(proxy, "gone.com", port) == NO_HOST

    run(scenario())


def test_the_default_resolver():
    async def scenario():
        async with running(private=["127.0.0.0/8", "::1/128"]) as (proxy, _, port):
            assert await ask(proxy, "localhost", port) == OK
            assert await ask(proxy, "127.0.0.1", port) == OK

    run(scenario())


def test_users():
    async def login(proxy, user, password, port):
        reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
        writer.write(bytes([5, 2, 0, 2]))
        assert await reader.readexactly(2) == bytes([5, 2])
        words = [bytes([len(x)]) + x.encode() for x in (user, password)]
        writer.write(b"\1" + b"".join(words) + request("127.0.0.1", port))
        assert await reader.readexactly(1) == b"\1"
        if (await reader.readexactly(1)) != b"\0":
            with contextlib.suppress(ConnectionResetError):
                assert await reader.read() == b""
            return None
        return (await read_reply(reader))[0]

    async def scenario():
        users = {"ci": "secret", "guest": "guest"}
        async with running(rules="allow * * user=ci", users=users) as (proxy, _, port):
            assert await login(proxy, "ci", "secret", port) == OK
            assert await login(proxy, "guest", "guest", port) == DENIED
            assert await login(proxy, "ci", "wrong", port) is None
            reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
            writer.write(bytes([5, 1, 0]))
            assert await reader.read() == bytes([5, 0xFF])

    run(scenario())
