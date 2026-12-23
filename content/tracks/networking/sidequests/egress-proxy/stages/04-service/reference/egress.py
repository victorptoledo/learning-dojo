"""An egress proxy: SOCKS5, a relay that keeps up, a policy, and a service that can be operated."""

import argparse
import asyncio
import errno
import hmac
import json
import re
import signal
import socket
import sys
from dataclasses import dataclass
from ipaddress import IPv4Address, IPv6Address, ip_address, ip_network
from pathlib import Path

NO_AUTH, PASSWORD, NO_METHOD = 0, 2, 0xFF
IPV4, DOMAIN, IPV6 = 1, 3, 4
OK, FAILURE, DENIED, NO_NETWORK, NO_HOST, REFUSED, _TTL, BAD_COMMAND, BAD_ADDRESS = range(9)


@dataclass(frozen=True)
class Request:
    command: int  # 1 is CONNECT
    host: str  # an address, or a name in lower case without a final dot
    port: int


class SocksError(Exception):
    """The request must be answered with this code."""

    def __init__(self, code):
        super().__init__(f"SOCKS error {code}")
        self.code = code


def parse_greeting(data):
    """(methods, bytes used), or None if more bytes are needed."""
    if data and data[0] != 5:
        raise ValueError("not SOCKS5")
    if len(data) < 2 or len(data) < 2 + data[1]:
        return None
    return list(data[2 : 2 + data[1]]), 2 + data[1]


def choose_method(methods, password):
    """The method to use when the proxy asks for a password, or not."""
    wanted = PASSWORD if password else NO_AUTH
    return wanted if wanted in methods else NO_METHOD


def parse_password(data):
    """((user, password), bytes used), or None if more bytes are needed."""
    if data and data[0] != 1:
        raise ValueError("not a password message")
    texts, pos = [], 1
    for _ in range(2):
        if len(data) <= pos or len(data) < pos + 1 + data[pos]:
            return None
        texts.append(bytes(data[pos + 1 : pos + 1 + data[pos]]).decode())
        pos += 1 + data[pos]
    return tuple(texts), pos


def parse_request(data):
    """(Request, bytes used), or None if more bytes are needed."""
    if data and data[0] != 5:
        raise ValueError("not SOCKS5")
    if len(data) < 5:
        return None
    kind = data[3]
    if kind not in (IPV4, DOMAIN, IPV6):
        raise SocksError(BAD_ADDRESS)
    start, size = (5, data[4]) if kind == DOMAIN else (4, 4 if kind == IPV4 else 16)
    end = start + size
    if len(data) < end + 2:
        return None
    raw = bytes(data[start:end])
    if kind == DOMAIN:
        host = raw.decode("ascii").lower().removesuffix(".")
        if not host or not host.isprintable() or " " in host:
            raise ValueError("bad name")
    else:
        host = str(IPv4Address(raw) if kind == IPV4 else IPv6Address(raw))
    return Request(data[1], host, int.from_bytes(data[end : end + 2])), end + 2


def encode_reply(code, host="0.0.0.0", port=0):
    """The answer to a request. `host` is always an address."""
    address = ip_address(host)
    kind = IPV4 if address.version == 4 else IPV6
    return bytes([5, code, 0, kind]) + address.packed + port.to_bytes(2)


@dataclass(frozen=True)
class Rule:
    allow: bool
    host: str
    first: int
    last: int
    user: str | None = None

    def matches(self, user, host, port):
        if not self.first <= port <= self.last or self.user not in (None, user):
            return False
        if self.host == "*" or self.host == host:
            return True
        if self.host.startswith("*."):
            return host.endswith(self.host[1:])
        network, address = _network(self.host), _address(host)
        return bool(network and address and address in network)


def _network(text):
    try:
        return ip_network(text)
    except ValueError:
        return None


def _address(text):
    try:
        address = ip_address(text)
    except ValueError:
        return None
    return getattr(address, "ipv4_mapped", None) or address


def parse_rules(text):
    """The rules in a text, one per line. ValueError with the line if one is wrong."""
    rules = []
    for number, line in enumerate(text.splitlines(), 1):
        words = line.partition("#")[0].split()
        if not words:
            continue
        try:
            rules.append(_rule(*words))
        except (TypeError, ValueError):
            raise ValueError(f"line {number}: bad rule: {line.strip()}") from None
    return rules


def _rule(action, host, ports, user=None):
    first, dash, last = ports.partition("-")
    if ports == "*":
        first, last = 0, 65535
    numbers = int(first), int(last if dash or ports == "*" else first)
    name = re.fullmatch(r"(\*\.)?[a-z0-9_-]+(\.[a-z0-9_-]+)*|\*", host.lower())
    if (
        action not in ("allow", "deny")
        or not (name or _network(host))
        or not 0 <= numbers[0] <= numbers[1] <= 65535
        or (user is not None and not re.fullmatch("user=.+", user))
    ):
        raise ValueError("bad rule")
    host = str(_network(host) or host.lower())
    return Rule(action == "allow", host, *numbers, user and user.removeprefix("user="))


class Policy:
    """Who may go where."""

    def __init__(self, rules, users=None, private=()):
        """`users`: name to password. `private`: networks allowed although they are not public."""
        self.rules, self.users = list(rules), dict(users or {})
        self.private = [ip_network(x) for x in private]

    def authenticate(self, user, password):
        known = self.users.get(user)
        same = hmac.compare_digest((known or "").encode(), password.encode())
        return same and known is not None

    def allows(self, user, host, port):
        """The first rule that matches decides. Without one, no."""
        return next((r.allow for r in self.rules if r.matches(user, host, port)), False)

    def safe(self, address):
        """A public address, or one of the private networks that were allowed."""
        address = _address(address)
        if any(address in network for network in self.private):
            return True
        return address.is_global and not address.is_multicast


async def system_resolve(host, port):
    """The addresses of a name, without repetitions."""
    loop = asyncio.get_running_loop()
    found = await loop.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    return list(dict.fromkeys(item[4][0] for item in found))


class Proxy:
    def __init__(
        self, host="127.0.0.1", port=0, connect_timeout=5.0, policy=None, resolve=None,
        handshake_timeout=10.0, idle=300.0, max_clients=100, log=None,
    ):  # fmt: skip
        self.host, self.port, self.connect_timeout = host, port, connect_timeout
        self.policy, self.resolve = policy, resolve or system_resolve
        self.handshake_timeout, self.idle, self.max_clients = handshake_timeout, idle, max_clients
        self.log = log or (lambda entry: None)
        self._server, self._clients = None, set()

    async def start(self):
        self._server = await asyncio.start_server(self._serve, self.host, self.port)
        self.port = self._server.sockets[0].getsockname()[1]

    async def stop(self, grace=0.0):
        """Accept nobody else, let the clients finish for `grace` seconds, and cut the rest."""
        self._server.close()
        if self._clients:
            _, late = await asyncio.wait(self._clients, timeout=grace)
            for task in late:
                task.cancel()
            await asyncio.gather(*late, return_exceptions=True)
        await self._server.wait_closed()

    async def _serve(self, reader, writer):
        started, task = asyncio.get_running_loop().time(), asyncio.current_task()
        entry = {
            "client": writer.get_extra_info("peername")[0], "user": None, "host": None,
            "port": None, "result": "ok", "sent": 0, "received": 0, "seconds": 0.0,
        }  # fmt: skip
        try:
            if len(self._clients) >= self.max_clients:
                entry["result"] = "busy"
                return
            self._clients.add(task)
            await self._talk(reader, writer, entry)
        except SocksError as error:
            writer.write(encode_reply(error.code))
            entry["result"] = "denied" if error.code == DENIED else "failed"
        except TimeoutError:
            entry["result"] = "timeout"
        except (OSError, EOFError, ValueError, ExceptionGroup):
            entry["result"] = "bad request" if entry["host"] is None else "broken"
        except asyncio.CancelledError:
            entry["result"] = "stopped"
            writer.transport.abort()
        finally:
            self._clients.discard(task)
            writer.close()
            entry["seconds"] = round(asyncio.get_running_loop().time() - started, 3)
            self.log(entry)

    async def _talk(self, reader, writer, entry):
        buffer = bytearray()
        async with asyncio.timeout(self.handshake_timeout):
            request = await self._handshake(reader, writer, buffer, entry)
        if request is None:
            entry["result"] = "bad login"
            return
        entry["host"], entry["port"] = request.host, request.port
        if request.command != 1:
            raise SocksError(BAD_COMMAND)
        up_reader, up_writer = await self._reach(entry["user"], request.host, request.port)
        try:
            writer.write(encode_reply(OK, *up_writer.get_extra_info("sockname")[:2]))
            up_writer.write(buffer)
            entry["sent"] += len(buffer)
            async with asyncio.timeout(self.idle) as limit, asyncio.TaskGroup() as group:
                group.create_task(self._pump(reader, up_writer, entry, "sent", limit))
                group.create_task(self._pump(up_reader, writer, entry, "received", limit))
        except BaseException:
            up_writer.transport.abort()  # do not wait for a side that does not read
            writer.transport.abort()
            raise
        finally:
            up_writer.close()

    async def _handshake(self, reader, writer, buffer, entry):
        """The request, or None if the client could not log in."""
        secured = bool(self.policy and self.policy.users)
        method = choose_method(await _read(reader, buffer, parse_greeting), secured)
        writer.write(bytes([5, method]))
        if method == NO_METHOD:
            return None
        if secured:
            user, password = await _read(reader, buffer, parse_password)
            accepted = self.policy.authenticate(user, password)
            writer.write(bytes([1, 0 if accepted else 1]))
            if not accepted:
                return None
            entry["user"] = user
        return await _read(reader, buffer, parse_request)

    async def _pump(self, reader, writer, entry, count, limit):
        """Copy until the end, and pass the end on. Every piece starts the idle time again."""
        clock = asyncio.get_running_loop().time
        while data := await reader.read(65536):
            limit.reschedule(clock() + self.idle)
            entry[count] += len(data)
            writer.write(data)
            await writer.drain()
            limit.reschedule(clock() + self.idle)
        writer.write_eof()

    async def _reach(self, user, host, port):
        """Connect if the policy agrees, to an address that was checked."""
        if self.policy is None:
            return await self._connect(host, port)
        if not self.policy.allows(user, host, port):
            raise SocksError(DENIED)
        try:
            async with asyncio.timeout(self.connect_timeout):
                addresses = await self.resolve(host, port)
        except OSError:
            raise SocksError(NO_HOST) from None
        failure = SocksError(DENIED)
        for address in filter(self.policy.safe, addresses):
            try:
                return await self._connect(address, port)
            except SocksError as error:
                failure = error
        raise failure

    async def _connect(self, host, port):
        try:
            async with asyncio.timeout(self.connect_timeout):
                return await asyncio.open_connection(host, port)
        except (TimeoutError, socket.gaierror):
            raise SocksError(NO_HOST) from None
        except ConnectionRefusedError:
            raise SocksError(REFUSED) from None
        except OSError as error:
            codes = {errno.ENETUNREACH: NO_NETWORK, errno.EHOSTUNREACH: NO_HOST}
            raise SocksError(codes.get(error.errno, FAILURE)) from None


async def _read(reader, buffer, parse):
    """Read until `parse` has a whole message. What comes after it stays in the buffer."""
    while (found := parse(buffer)) is None:
        data = await reader.read(4096)
        if not data:
            raise EOFError
        buffer += data
    del buffer[: found[1]]
    return found[0]


def read_users(text):
    """The users in a text with `name:password` lines."""
    pairs = [line.partition(":") for line in text.splitlines() if line.strip()]
    if not all(name and colon and password for name, colon, password in pairs):
        raise ValueError("every line must be name:password")
    return {name: password for name, _, password in pairs}


async def _run(proxy, grace):
    await proxy.start()
    print(f"listening on {proxy.host}:{proxy.port}", file=sys.stderr, flush=True)
    stop, loop = asyncio.Event(), asyncio.get_running_loop()
    for name in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(name, stop.set)
    await stop.wait()
    await proxy.stop(grace)


def main(argv=None):
    parser = argparse.ArgumentParser(description="An egress proxy that speaks SOCKS5")
    parser.add_argument("rules", type=Path, help="file with the rules")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=1080)
    parser.add_argument("--users", type=Path, help="file with name:password lines")
    parser.add_argument("--private", action="append", default=[], metavar="NETWORK")
    parser.add_argument("--grace", type=float, default=10.0)
    args = parser.parse_args(argv)
    try:
        rules = parse_rules(args.rules.read_text(encoding="utf-8"))
        users = read_users(args.users.read_text(encoding="utf-8")) if args.users else None
        policy = Policy(rules, users, args.private)
    except (OSError, ValueError) as error:
        print(f"egress: {error}", file=sys.stderr)
        return 1
    log = lambda entry: print(json.dumps(entry), flush=True)  # noqa: E731
    asyncio.run(_run(Proxy(args.host, args.port, policy=policy, log=log), args.grace))
    return 0


if __name__ == "__main__":
    sys.exit(main())
