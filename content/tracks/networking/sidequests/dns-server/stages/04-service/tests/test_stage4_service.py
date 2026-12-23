import socket
import struct
import subprocess
import sys
import time
from ipaddress import ip_address

import dnsd
import pytest
from dnsd import Server, main, parse_zone

ZONE = """
$TTL 60
@ SOA ns1 admin 1 1 1 1 1
@ NS ns1
ns1 A 127.0.0.1
www A 192.0.2.80
"""
ZONE += "\n".join(f"huge A 10.1.0.{i}" for i in range(1, 101))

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


@pytest.fixture
def server():
    with Server([parse_zone(ZONE, "example.com")], idle=0.6) as s:
        yield s


def ask_udp(port, data, timeout=5):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(timeout)
        sock.sendto(data, ("127.0.0.1", port))
        return sock.recv(65535)


def connect(server):
    return socket.create_connection(("127.0.0.1", server.port), timeout=5)


def framed(data):
    return len(data).to_bytes(2) + data


def receive(sock):
    def exactly(n):
        data = b""
        while len(data) < n:
            part = sock.recv(n - len(data))
            if not part:
                return b""
            data += part
        return data

    return exactly(int.from_bytes(exactly(2)))


def test_udp(server):
    assert read(ask_udp(server.port, query("www.example.com")))[2] == ["www.example.com 60 A 192.0.2.80"]


def test_truncated_over_udp_and_complete_over_tcp(server):
    assert read(ask_udp(server.port, query("huge.example.com")))[0] & 0x0200
    with connect(server) as sock:
        sock.sendall(framed(query("huge.example.com")))
        assert len(read(receive(sock))[2]) == 100


def test_several_queries_in_one_connection_in_small_pieces(server):
    with connect(server) as sock:
        data = framed(query("www.example.com", ident=1)) + framed(query("x.example.com", ident=2))
        for start in range(0, len(data), 7):
            sock.sendall(data[start : start + 7])
            time.sleep(0.005)
        assert [receive(sock)[:2] for _ in range(2)] == [b"\0\x01", b"\0\x02"]


def test_silent_clients_do_not_stop_others_and_are_closed(server):
    silent = [connect(server) for _ in range(5)]
    with connect(server) as sock:
        sock.sendall(framed(query("www.example.com")))
        assert receive(sock)
    start = time.monotonic()
    for sock in silent:
        assert sock.recv(1) == b""
        sock.close()
    assert time.monotonic() - start < 3


def test_a_message_without_an_answer_closes_the_connection(server):
    with connect(server) as sock:
        sock.sendall(framed(b"hello"))
        assert receive(sock) == b""


def test_noise_does_not_stop_it(server):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        for data in (b"", b"x", b"\xff" * 600, bytes(12)):
            sock.sendto(data, ("127.0.0.1", server.port))
    assert ask_udp(server.port, query("www.example.com"))


def test_a_bug_is_a_servfail(server, monkeypatch):
    def broken(*_args, **_kwargs):
        raise RuntimeError("bug")

    monkeypatch.setattr(dnsd, "lookup", broken)
    data = ask_udp(server.port, query("www.example.com", ident=99))
    assert (data[:2], data[3] & 15, data[2] & 0x80) == (b"\0\x63", 2, 0x80)
    monkeypatch.undo()
    assert ask_udp(server.port, query("www.example.com"))[3] & 15 == 0


def test_stats(server):
    ask_udp(server.port, query("www.example.com"))
    ask_udp(server.port, query("no.example.com"))
    ask_udp(server.port, query("example.net"))
    with connect(server) as sock:
        sock.sendall(framed(query("www.example.com")))
        receive(sock)
        sock.sendall(framed(b"hello"))
        receive(sock)
    assert dict(server.stats) == {
        "udp": 3, "tcp": 2, "ignored": 1, "NOERROR": 2, "NXDOMAIN": 1, "REFUSED": 1,
    }  # fmt: skip


def test_stop_frees_the_port():
    zones = [parse_zone(ZONE, "example.com")]
    first = Server(zones)
    first.start()
    port = first.port
    assert ask_udp(port, query("www.example.com"))
    first.stop()
    with Server(zones, port=port) as second:
        assert second.port == port
        assert ask_udp(port, query("www.example.com"))


def test_check(tmp_path, capsys):
    one, two = tmp_path / "example.com.zone", tmp_path / "example.org.zone"
    one.write_text(ZONE)
    two.write_text(ZONE.split("huge")[0])
    assert main(["--check", str(one), str(two)]) == 0
    assert capsys.readouterr().out == "example.com: 104 records\nexample.org: 4 records\n"


def test_bad_files(tmp_path, capsys):
    bad = tmp_path / "example.com.zone"
    bad.write_text("$TTL 1\n@ WHAT 1\n")
    assert main(["--check", str(bad)]) == 1
    assert capsys.readouterr().err.startswith(f"{bad}: line 2: ")
    missing = tmp_path / "missing.zone"
    assert main([str(missing)]) == 1
    assert capsys.readouterr().err.startswith(f"{missing}: ")


def test_the_program_serves(tmp_path):
    path = tmp_path / "example.com.zone"
    path.write_text(ZONE)
    command = [sys.executable, dnsd.__file__, "--port", "0", str(path)]
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as process:
        try:
            line = process.stdout.readline().strip()
            assert line.startswith("serving on 127.0.0.1:")
            assert read(ask_udp(int(line.rsplit(":", 1)[1]), query("www.example.com")))[2]
        finally:
            process.terminate()
