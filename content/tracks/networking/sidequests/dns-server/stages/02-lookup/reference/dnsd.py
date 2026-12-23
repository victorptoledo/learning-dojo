"""An authoritative DNS server: the zone file, the lookup, the wire and the sockets."""

import re
from dataclasses import dataclass, field, replace
from ipaddress import IPv4Address, IPv6Address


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
