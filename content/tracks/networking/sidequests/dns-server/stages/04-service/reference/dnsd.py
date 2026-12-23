"""An authoritative DNS server: the zone file, the lookup, the wire and the sockets."""

import argparse
import re
import socketserver
import struct
import sys
import threading
from collections import Counter
from dataclasses import dataclass, field, replace
from ipaddress import IPv4Address, IPv6Address
from pathlib import Path


@dataclass(frozen=True)
class Record:
    name: str  # lower case, complete, without the final dot
    ttl: int
    type: str
    value: str


@dataclass
class Zone:
    origin: str
    records: dict[str, dict[str, list[Record]]] = field(default_factory=dict)  # name -> type -> list


TYPES = {"A": 1, "NS": 2, "CNAME": 5, "SOA": 6, "MX": 15, "TXT": 16, "AAAA": 28}
UNITS = {"": 1, "S": 1, "M": 60, "H": 3600, "D": 86400, "W": 604800}
LABEL = re.compile(r"\*|[a-z0-9_]([a-z0-9_-]{0,61}[a-z0-9_])?")


def parse_zone(text, origin=None):
    """The zone in a zone file. ValueError if anything is wrong with it."""
    origin = _name(origin.removesuffix(".") + ".", None) if origin else None
    zone, default_ttl, owner = None, None, None
    for number, indented, tokens in _entries(text):
        try:
            if tokens[0] == "$ORIGIN":
                origin = _name(_only(tokens), origin)
            elif tokens[0] == "$TTL":
                default_ttl = _seconds(_only(tokens))
            elif tokens[0].startswith("$"):
                raise ValueError(f"unknown directive {tokens[0]}")
            else:
                if not indented:
                    owner = _name(tokens.pop(0), origin)
                if owner is None:
                    raise ValueError("no name")
                record = _record(owner, tokens, origin, default_ttl)
                zone = zone or Zone(owner)
                same = zone.records.setdefault(owner, {}).setdefault(record.type, [])
                if record.value not in [r.value for r in same]:
                    same.append(record)
        except ValueError as error:
            raise ValueError(f"line {number}: {error}") from None
    _check(zone)
    return zone


def _entries(text):
    """(line number, starts with a space, tokens) of each entry; parentheses join lines."""
    entry, depth = None, 0
    for number, line in enumerate(text.splitlines(), 1):
        for token in re.findall(r'"[^"]*"|;.*|[()]|[^\s;()"]+|"', line):
            if token.startswith(";"):
                break
            if token == '"':
                raise ValueError(f"line {number}: quote without an end")
            entry = entry or (number, line[0].isspace(), [])
            if token in "()":
                depth += 1 if token == "(" else -1
                if depth not in (0, 1):
                    raise ValueError(f"line {number}: parentheses do not match")
            else:
                entry[2].append(token)
        if entry and not depth:
            if entry[2]:
                yield entry
            entry = None
    if depth:
        raise ValueError(f"line {entry[0]}: parentheses do not match")


def _only(tokens):
    if len(tokens) != 2:
        raise ValueError(f"{tokens[0]} needs one value")
    return tokens[1]


def _name(text, origin):
    text = text.lower()
    if text != "@" and text.endswith("."):
        name = text[:-1]
    elif origin is None:
        raise ValueError(f"{text} is relative and there is no origin") if text else ValueError("no name")
    else:
        name = origin if text == "@" else f"{text}.{origin}"
    labels = name.split(".")
    if len(name) > 253 or not all(LABEL.fullmatch(x) for x in labels) or "*" in labels[1:]:
        raise ValueError(f"bad name {text}")
    return name


def _seconds(text):
    match = re.fullmatch(r"(\d+)([SMHDW]?)", text.upper(), re.ASCII)
    if not match:
        raise ValueError(f"bad time {text}")
    return int(match[1]) * UNITS[match[2]]


def _record(owner, tokens, origin, ttl):
    while tokens and (tokens[0].upper() == "IN" or tokens[0][0].isdigit()):
        word = tokens.pop(0)
        ttl = ttl if word.upper() == "IN" else _seconds(word)
    kind = tokens[0].upper() if tokens else ""
    if kind not in TYPES:
        raise ValueError(f"unknown type {kind}".strip())
    if ttl is None:
        raise ValueError("no TTL")
    return Record(owner, ttl, kind, _value(kind, tokens[1:], origin))


def _value(kind, data, origin):
    wanted = {"SOA": 7, "MX": 2}.get(kind, 1)
    if len(data) != wanted and not (kind == "TXT" and data):
        raise ValueError(f"{kind} needs {wanted} values")
    match kind:
        case "A":
            return str(IPv4Address(data[0]))
        case "AAAA":
            return str(IPv6Address(data[0]))
        case "TXT":
            return "".join(x.strip('"') for x in data)
        case "MX":
            if not data[0].isdecimal() or int(data[0]) > 65535:
                raise ValueError(f"bad preference {data[0]}")
            return f"{int(data[0])} {_name(data[1], origin)}"
        case "SOA":
            names = [_name(x, origin) for x in data[:2]]
            return " ".join(names + [str(_seconds(x)) for x in data[2:]])
        case _:
            return _name(data[0], origin)


def _check(zone):
    if zone is None:
        raise ValueError("the zone is empty")
    apex = zone.records[zone.origin]
    if len(apex.get("SOA", [])) != 1 or not apex.get("NS"):
        raise ValueError("the zone must begin with its SOA and have NS records")
    for name, types in zone.records.items():
        if not _inside(name, zone.origin):
            raise ValueError(f"{name} is outside the zone")
        if "SOA" in types and name != zone.origin:
            raise ValueError(f"SOA at {name}")
        if "CNAME" in types and (len(types) > 1 or len(types["CNAME"]) > 1):
            raise ValueError(f"CNAME and other records at {name}")


def _inside(name, zone):
    return name == zone or name.endswith("." + zone)


@dataclass
class Result:
    rcode: str
    authoritative: bool = True
    answers: list[Record] = field(default_factory=list)
    authority: list[Record] = field(default_factory=list)
    additional: list[Record] = field(default_factory=list)


def lookup(zone, name, rtype):
    """What the zone says about a name and a type."""
    name = name.lower().removesuffix(".")
    if not _inside(name, zone.origin):
        return Result("REFUSED", authoritative=False)
    result, seen = Result("NOERROR"), set()
    while _inside(name, zone.origin) and name not in seen:
        seen.add(name)
        if cut := _cut(zone, name):
            result.authority = zone.records[cut]["NS"]
            result.authoritative = bool(result.answers)
            break
        types = _find(zone, name)
        if types is None:
            result.rcode = "NXDOMAIN"
            result.authority = [_negative(zone)]
            break
        if rtype not in types and "CNAME" in types:
            result.answers += types["CNAME"]
            name = types["CNAME"][0].value
            continue
        result.answers += types.get(rtype, [])
        if rtype not in types:
            result.authority = [_negative(zone)]
        break
    result.additional = _addresses(zone, result.answers + result.authority)
    return result


def _cut(zone, name):
    """The highest delegation at or above the name."""
    labels = name.split(".")
    for start in range(len(labels) - zone.origin.count(".") - 2, -1, -1):
        above = ".".join(labels[start:])
        if "NS" in zone.records.get(above, {}):
            return above
    return None


def _find(zone, name):
    """The records of a name by type, made from a wildcard if needed. None if it does not exist."""
    if name in zone.records:
        return zone.records[name]
    if _exists(zone, name):
        return {}
    parent = name.partition(".")[2]
    while not _exists(zone, parent):
        parent = parent.partition(".")[2]
    wildcard = zone.records.get("*." + parent)
    if wildcard is None:
        return None
    return {kind: [replace(r, name=name) for r in found] for kind, found in wildcard.items()}


def _exists(zone, name):
    """Also true for a name with nothing of its own but with names below it."""
    return any(_inside(known, name) for known in zone.records)


def _negative(zone):
    soa = zone.records[zone.origin]["SOA"][0]
    return replace(soa, ttl=min(soa.ttl, int(soa.value.split()[-1])))


def _addresses(zone, records):
    found = []
    for record in records:
        if record.type in ("NS", "MX"):
            types = zone.records.get(record.value.split()[-1], {})
            found += [r for kind in ("A", "AAAA") for r in types.get(kind, []) if r not in found]
    return found


RCODES = {"NOERROR": 0, "FORMERR": 1, "SERVFAIL": 2, "NXDOMAIN": 3, "NOTIMP": 4, "REFUSED": 5}
UDP_LIMIT = 1232
HEADER = struct.Struct("!6H")
FIXED = struct.Struct("!HHIH")  # type, class, TTL, length of the data
OPT = b"\0" + FIXED.pack(41, UDP_LIMIT, 0, 0)


def answer(zones, data, udp=True):
    """The bytes of the response to the bytes of a query, or None to stay silent."""
    if len(data) < HEADER.size:
        return None
    ident, flags, *counts = HEADER.unpack_from(data)
    if flags & 0x8000:
        return None
    flags = 0x8000 | flags & 0x7900  # keep the opcode and "recursion desired"
    if flags & 0x7800:
        return _header(ident, flags, "NOTIMP")
    try:
        name, end = _read_name(data, HEADER.size)
        rtype, rclass = struct.unpack_from("!HH", data, end)
        size = _edns_size(data, end + 4, sum(counts[1:]))
    except (ValueError, struct.error, IndexError):
        return _header(ident, flags, "FORMERR")
    if counts[0] != 1:
        return _header(ident, flags, "FORMERR")
    question = data[HEADER.size : end + 4]
    holders = [z for z in zones if _inside(name, z.origin)]
    if 251 <= rtype <= 255:
        result = Result("NOTIMP", authoritative=False)
    elif rclass != 1 or not holders:
        result = Result("REFUSED", authoritative=False)
    else:
        kind = next((k for k, code in TYPES.items() if code == rtype), f"TYPE{rtype}")
        result = lookup(max(holders, key=lambda z: len(z.origin)), name, kind)
    limit = min(max(512, size or 0), UDP_LIMIT) if udp else 65535
    return _encode(ident, flags, question, name, result, limit, OPT if size is not None else b"")


def _header(ident, flags, rcode, counts=(0, 0, 0, 0)):
    return HEADER.pack(ident, flags | RCODES[rcode], *counts)


def _read_name(data, pos):
    """A name without compression, and the position after it."""
    labels = []
    while size := data[pos]:
        label = data[pos + 1 : pos + 1 + size]
        if size > 63 or len(label) < size or b"." in label:
            raise ValueError("bad label")
        labels.append(label.decode("ascii").lower())
        pos += 1 + size
    return ".".join(labels), pos + 1


def _edns_size(data, pos, count):
    """The UDP size in the OPT record, or None without one."""
    size = None
    for _ in range(count):
        name, pos = _read_name(data, pos)
        rtype, rclass, _, length = FIXED.unpack_from(data, pos)
        pos += FIXED.size + length
        if pos > len(data) or (rtype == 41 and (name or size is not None)):
            raise ValueError("bad record")
        if rtype == 41:
            size = rclass
    return size


def _encode(ident, flags, question, name, result, limit, opt):
    flags |= 0x0400 if result.authoritative else 0
    out, names = bytearray(HEADER.size) + question, {}
    _remember(names, name, HEADER.size)
    room = limit - len(opt)
    counts = [1, len(result.answers), len(result.authority), 1 if opt else 0]
    for record in result.answers + result.authority:
        _write(out, names, record)
    if len(out) > room:
        flags |= 0x0200
        out, counts[1:3] = out[: HEADER.size + len(question)], (0, 0)
    else:
        for record in result.additional:
            before = len(out)
            _write(out, names, record)
            if len(out) > room:
                del out[before:]
                break
            counts[3] += 1
    out[: HEADER.size] = _header(ident, flags, result.rcode, counts)
    return bytes(out + opt)


def _remember(names, name, pos):
    """Note where each ending of a name begins, for later pointers."""
    while name:
        if pos < 0x4000:
            names.setdefault(name, pos)
        pos += 1 + len(name.partition(".")[0])
        name = name.partition(".")[2]


def _write_name(out, names, name):
    start, whole = len(out), name
    while name and name not in names:
        label, _, name = name.partition(".")
        out += bytes([len(label)]) + label.encode()
    out += (0xC000 | names[name]).to_bytes(2) if name else b"\0"
    known = dict(names)
    _remember(names, whole, start)
    names |= known


def _write(out, names, record):
    _write_name(out, names, record.name)
    out += FIXED.pack(TYPES[record.type], 1, record.ttl, 0)
    start, words = len(out), record.value.split(" ")
    match record.type:
        case "A":
            out += IPv4Address(record.value).packed
        case "AAAA":
            out += IPv6Address(record.value).packed
        case "TXT":
            text = record.value.encode()
            for i in range(0, len(text) or 1, 255):
                part = text[i : i + 255]
                out += bytes([len(part)]) + part
        case "MX":
            out += int(words[0]).to_bytes(2)
            _write_name(out, names, words[1])
        case "SOA":
            for word in words[:2]:
                _write_name(out, names, word)
            out += struct.pack("!5I", *map(int, words[2:]))
        case _:
            _write_name(out, names, record.value)
    out[start - 2 : start] = (len(out) - start).to_bytes(2)


class Server:
    """The zones on a UDP and a TCP socket with the same port. Port 0 chooses a free one."""

    def __init__(self, zones, host="127.0.0.1", port=0, idle=5.0):
        self.zones, self.host, self.port, self.idle = list(zones), host, port, idle
        self.stats = Counter()
        self._lock = threading.Lock()
        self._servers = []

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *_):
        self.stop()

    def start(self):
        for attempt in range(20):
            tcp = _Tcp((self.host, self.port), _TcpHandler)
            port = tcp.server_address[1]
            try:
                udp = _Udp((self.host, port), _UdpHandler)
            except OSError:
                tcp.server_close()
                if self.port or attempt == 19:
                    raise
                continue
            break
        self.port, self._servers = port, [udp, tcp]
        for server in self._servers:
            server.owner = self
            threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()

    def stop(self):
        for server in self._servers:
            server.shutdown()
            server.server_close()
        self._servers = []

    def reply(self, data, udp):
        """Answer and count. A bug in one answer must not stop the server."""
        try:
            response = answer(self.zones, data, udp)
        except Exception:
            response = _header(int.from_bytes(data[:2]), 0x8000, "SERVFAIL")
        with self._lock:
            self.stats["udp" if udp else "tcp"] += 1
            if response is None:
                self.stats["ignored"] += 1
            else:
                code = response[3] & 15
                self.stats[next(name for name, n in RCODES.items() if n == code)] += 1
        return response


class _Udp(socketserver.ThreadingUDPServer):
    daemon_threads = True


class _Tcp(socketserver.ThreadingTCPServer):
    daemon_threads = True
    block_on_close = False
    allow_reuse_address = True


class _UdpHandler(socketserver.BaseRequestHandler):
    def handle(self):
        data, sock = self.request
        if response := self.server.owner.reply(data, udp=True):
            sock.sendto(response, self.client_address)


class _TcpHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(self.server.owner.idle)
        try:
            while len(size := self.rfile.read(2)) == 2:
                data = self.rfile.read(int.from_bytes(size))
                if len(data) < int.from_bytes(size):
                    return
                response = self.server.owner.reply(data, udp=False)
                if response is None:
                    return
                self.wfile.write(len(response).to_bytes(2) + response)
        except OSError:
            pass  # too slow, or gone


def main(argv=None):
    parser = argparse.ArgumentParser(description="An authoritative DNS server")
    parser.add_argument("files", nargs="+", type=Path, help="zone files, such as example.com.zone")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5353)
    parser.add_argument("--check", action="store_true", help="only read the files")
    args = parser.parse_args(argv)
    zones = []
    for path in args.files:
        try:
            zones.append(parse_zone(path.read_text(encoding="utf-8"), path.stem + "."))
        except (OSError, ValueError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            return 1
    if args.check:
        for zone in zones:
            count = sum(len(found) for types in zone.records.values() for found in types.values())
            print(f"{zone.origin}: {count} records")
        return 0
    with Server(zones, args.host, args.port) as server:
        print(f"serving on {server.host}:{server.port}", flush=True)
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
