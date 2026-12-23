import asyncio
import contextlib
import json
import signal
import socket
import subprocess
import sys
from ipaddress import ip_address

import egress
import pytest
from egress import DENIED, OK, Policy, Proxy, main, parse_rules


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


@contextlib.asynccontextmanager
async def running(handler=None, rules="allow * *", users=None, **kwargs):
    async def echo(reader, writer):
        while data := await reader.read(65536):
            writer.write(data)
        writer.close()

    server = await asyncio.start_server(handler or echo, "127.0.0.1", 0)
    log = []
    policy = Policy(parse_rules(rules), users, ["127.0.0.0/8"])
    proxy = Proxy(policy=policy, log=log.append, **kwargs)
    await proxy.start()
    try:
        yield proxy, server.sockets[0].getsockname()[1], log
    finally:
        await proxy.stop()
        server.close()


async def connect(proxy, port, host="127.0.0.1"):
    reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
    writer.write(bytes([5, 1, 0]) + request(host, port))
    await reader.readexactly(2)
    return reader, writer, (await read_reply(reader))[0]


async def entries(log, count=1):
    async with asyncio.timeout(5):
        while len(log) < count:
            await asyncio.sleep(0.01)
    return log


async def closed(reader):
    with contextlib.suppress(ConnectionResetError):
        assert await asyncio.wait_for(reader.read(), 5) == b""


def test_the_log_of_a_good_connection():
    async def scenario():
        async with running() as (proxy, port, log):
            reader, writer, _ = await connect(proxy, port)
            writer.write(b"x" * 1000)
            await reader.readexactly(1000)
            assert log == []
            writer.write_eof()
            assert await reader.read() == b""
            entry = (await entries(log))[0]
            seconds = entry.pop("seconds")
            assert 0 <= seconds < 5 and seconds == round(seconds, 3)
            assert entry == {
                "client": "127.0.0.1", "user": None, "host": "127.0.0.1", "port": port,
                "result": "ok", "sent": 1000, "received": 1000,
            }  # fmt: skip

    run(scenario())


def test_early_data_is_counted():
    async def scenario():
        async with running() as (proxy, port, log):
            reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
            writer.write(bytes([5, 1, 0]) + request("127.0.0.1", port) + b"early")
            writer.write_eof()
            assert (await reader.read()).endswith(b"early")
            entry = (await entries(log))[0]
            assert (entry["result"], entry["sent"], entry["received"]) == ("ok", 5, 5)

    run(scenario())


def test_results_that_are_not_ok():
    async def scenario():
        async with running(rules="allow 127.0.0.1 1-65535") as (proxy, port, log):
            assert (await connect(proxy, port, "other.com"))[2] == DENIED
            server = await asyncio.start_server(lambda r, w: w.close(), "127.0.0.1", 0)
            unused = server.sockets[0].getsockname()[1]
            server.close()
            await server.wait_closed()
            await entries(log)
            await connect(proxy, unused)
            await entries(log, 2)
            for start in (b"GET /", b"", bytes([5, 1, 0, 5])):
                reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
                writer.write(start)
                writer.write_eof()
                with contextlib.suppress(ConnectionResetError):
                    await reader.read()
            await entries(log, 5)
        got = [(e["result"], e["host"], e["port"]) for e in log]
        bad = ("bad request", None, None)
        assert got == [("denied", "other.com", port), ("failed", "127.0.0.1", unused), bad, bad, bad]

    run(scenario())


def test_logins_in_the_log():
    async def login(proxy, port, methods, user, password):
        reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
        writer.write(bytes([5, 1, methods]))
        if (await reader.readexactly(2))[1] == 2:
            writer.write(bytes([1, len(user)]) + user + bytes([len(password)]) + password)
            await reader.readexactly(2)
            writer.write(request("127.0.0.1", port))
        with contextlib.suppress(OSError):
            writer.write_eof()
            await reader.read()

    async def scenario():
        async with running(users={"ci": "secret"}) as (proxy, port, log):
            await login(proxy, port, 2, b"ci", b"secret")
            await entries(log)
            await login(proxy, port, 2, b"secret", b"ci")
            await entries(log, 2)
            await login(proxy, port, 0, b"", b"")
            await entries(log, 3)
        assert [(e["result"], e["user"]) for e in log] == [
            ("ok", "ci"), ("bad login", None), ("bad login", None),
        ]  # fmt: skip
        assert "secret" not in repr(log)

    run(scenario())


def test_a_slow_handshake():
    async def scenario():
        async with running(handshake_timeout=0.3) as (proxy, port, log):
            reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
            writer.write(bytes([5, 1, 0]))
            await reader.readexactly(2)
            for byte in (b"\5", b"\1", b"\0"):
                await asyncio.sleep(0.05)
                writer.write(byte)
            await closed(reader)
            assert (await entries(log))[0]["result"] == "timeout"
            reader, writer, _ = await connect(proxy, port)
            await asyncio.sleep(0.5)
            writer.write(b"still here")
            assert await reader.readexactly(10) == b"still here"

    run(scenario())


def test_an_idle_connection():
    async def scenario():
        async with running(idle=0.3) as (proxy, port, log):
            reader, writer, _ = await connect(proxy, port)
            for _ in range(5):
                writer.write(b"x")
                await reader.readexactly(1)
                await asyncio.sleep(0.12)
            assert log == []
            await closed(reader)
            assert (await entries(log))[0]["result"] == "timeout"

    run(scenario())


def test_one_direction_is_enough_not_to_be_idle():
    async def handler(_reader, writer):
        for _ in range(8):
            writer.write(b"x")
            await asyncio.sleep(0.1)
        writer.close()

    async def scenario():
        async with running(handler, idle=0.4) as (proxy, port, log):
            reader, writer, _ = await connect(proxy, port)
            assert await reader.read() == b"x" * 8
            writer.close()
            assert (await entries(log))[0]["result"] == "ok"

    run(scenario())


def test_idle_also_with_a_client_that_does_not_read():
    async def handler(_reader, writer):
        with contextlib.suppress(OSError):
            while True:
                writer.write(bytes(65536))
                await writer.drain()

    async def scenario():
        async with running(handler, idle=0.4) as (proxy, port, log):
            _, writer, _ = await connect(proxy, port)
            assert (await entries(log))[0]["result"] == "timeout"
            writer.transport.abort()

    run(scenario())


def test_too_many_clients():
    async def scenario():
        async with running(max_clients=2) as (proxy, port, log):
            first, second = await connect(proxy, port), await connect(proxy, port)
            reader, _ = await asyncio.open_connection("127.0.0.1", proxy.port)
            await closed(reader)
            assert (await entries(log))[0]["result"] == "busy"
            first[1].write_eof()
            await first[0].read()
            await entries(log, 2)
            assert (await connect(proxy, port))[2] == OK
            second[1].write(b"ok")
            assert await second[0].readexactly(2) == b"ok"

    run(scenario())


def test_a_broken_connection():
    async def handler(reader, writer):
        await reader.read(1)
        writer.transport.get_extra_info("socket").setsockopt(
            socket.SOL_SOCKET, socket.SO_LINGER, b"\1\0\0\0\0\0\0\0"
        )
        writer.transport.abort()

    async def scenario():
        async with running(handler) as (proxy, port, log):
            _, writer, _ = await connect(proxy, port)
            writer.write(b"x")
            assert (await entries(log))[0]["result"] == "broken"

    run(scenario())


def test_stop_lets_the_clients_finish():
    async def scenario():
        async with running() as (proxy, port, log):
            quick, slow = await connect(proxy, port), await connect(proxy, port)
            stopping = asyncio.create_task(proxy.stop(grace=0.6))
            await asyncio.sleep(0.1)
            with pytest.raises(OSError):
                await asyncio.open_connection("127.0.0.1", proxy.port)
            quick[1].write(b"last")
            quick[1].write_eof()
            assert await quick[0].read() == b"last"
            assert not stopping.done()
            await stopping
            await closed(slow[0])
            assert [e["result"] for e in log] == ["ok", "stopped"]

    run(scenario())


def test_stop_does_not_wait_without_a_reason():
    async def scenario():
        async with running() as (proxy, port, log):
            _, writer, _ = await connect(proxy, port)
            stopping = asyncio.create_task(proxy.stop(grace=15))
            await asyncio.sleep(0.05)
            writer.write_eof()
            await asyncio.wait_for(stopping, 3)
            assert [e["result"] for e in log] == ["ok"]

    run(scenario())


def test_main_with_bad_files(tmp_path, capsys):
    rules, users = tmp_path / "rules.txt", tmp_path / "users.txt"
    assert main([str(rules)]) == 1
    assert capsys.readouterr().err.startswith("egress: ")
    rules.write_text("allow a\n")
    assert main([str(rules)]) == 1
    assert capsys.readouterr().err.startswith("egress: line 1: ")
    rules.write_text("allow * *\n")
    users.write_text("ci\n")
    assert main([str(rules), "--users", str(users)]) == 1
    assert main([str(rules), "--private", "10.0.0.1/8"]) == 1


def test_the_program(tmp_path):
    rules, users = tmp_path / "rules.txt", tmp_path / "users.txt"
    rules.write_text("allow * * user=ci\n")
    users.write_text("ci:pass:word\n")
    command = [
        sys.executable, egress.__file__, str(rules), "--port", "0", "--users", str(users),
        "--private", "127.0.0.0/8", "--private", "::1/128", "--grace", "0.2",
    ]  # fmt: skip

    async def talk(port):
        server = await asyncio.start_server(lambda r, w: (w.write(b"hi"), w.close()), "127.0.0.1", 0)
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        login = bytes([1, 2]) + b"ci" + bytes([9]) + b"pass:word"
        target = server.sockets[0].getsockname()[1]
        writer.write(bytes([5, 1, 2]) + login + request("localhost", target))
        writer.write_eof()
        data = await reader.read()
        server.close()
        return data, target

    pipes = {"stdout": subprocess.PIPE, "stderr": subprocess.PIPE, "text": True}
    with subprocess.Popen(command, **pipes) as process:
        try:
            line = process.stderr.readline().strip()
            assert line.startswith("listening on 127.0.0.1:")
            data, target = run(talk(int(line.rsplit(":", 1)[1])))
            assert data.startswith(bytes([5, 2, 1, 0, 5, 0])) and data.endswith(b"hi")
            entry = json.loads(process.stdout.readline())
            assert (entry["user"], entry["host"], entry["port"]) == ("ci", "localhost", target)
            process.send_signal(signal.SIGTERM)
            assert process.wait(5) == 0
        finally:
            process.kill()
