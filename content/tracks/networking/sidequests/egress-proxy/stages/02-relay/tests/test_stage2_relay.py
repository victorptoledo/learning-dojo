import asyncio
import contextlib
import socket
from ipaddress import ip_address

import pytest
from egress import (
    BAD_ADDRESS, BAD_COMMAND, NO_HOST, OK, REFUSED, Proxy,
)  # fmt: skip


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
async def running(handler=None, **kwargs):
    """A proxy and a server; without a handler, the server repeats what it gets."""

    async def echo(reader, writer):
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
        writer.close()

    server = await asyncio.start_server(handler or echo, "127.0.0.1", 0)
    proxy = Proxy(**kwargs)
    await proxy.start()
    try:
        yield proxy, server.sockets[0].getsockname()[1]
    finally:
        await proxy.stop()
        server.close()


async def connect(proxy, host, port, extra=b""):
    reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
    writer.write(bytes([5, 1, 0]))
    assert await reader.readexactly(2) == bytes([5, 0])
    writer.write(request(host, port) + extra)
    return reader, writer, await read_reply(reader)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.mark.parametrize("host", ["127.0.0.1", "localhost"])
def test_connect_and_talk(host):
    async def scenario():
        async with running() as (proxy, port):
            reader, writer, (code, address, local) = await connect(proxy, host, port)
            assert (code, address) == (OK, "127.0.0.1")
            assert local not in (0, port, proxy.port)
            for text in (b"hello", b"again"):
                writer.write(text)
                assert await reader.readexactly(5) == text
            writer.close()

    run(scenario())


def test_the_reply_has_the_address_of_the_new_connection():
    async def scenario():
        peers = []

        async def handler(_reader, writer):
            peers.append(writer.get_extra_info("peername"))
            writer.close()

        async with running(handler) as (proxy, port):
            reader, writer, (_, address, local) = await connect(proxy, "127.0.0.1", port)
            assert await reader.read() == b""
            writer.close()
            assert peers == [(address, local)]

    run(scenario())


def test_an_ipv4_request_byte_by_byte_and_early_data():
    async def scenario():
        async with running() as (proxy, port):
            reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
            data = bytes([5, 1, 0]) + bytes([5, 1, 0, 1, 127, 0, 0, 1]) + port.to_bytes(2) + b"early"
            for byte in data:
                writer.write(bytes([byte]))
                await asyncio.sleep(0.001)
            assert await reader.readexactly(2) == bytes([5, 0])
            assert (await read_reply(reader))[0] == OK
            assert await reader.readexactly(5) == b"early"

            reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
            writer.write(data)
            await reader.readexactly(2)
            await read_reply(reader)
            assert await reader.readexactly(5) == b"early"

    run(scenario())


def test_the_client_can_finish_sending_and_still_receive():
    async def handler(reader, writer):
        data = await reader.read()
        await asyncio.sleep(0.05)
        writer.write(f"{len(data)} bytes".encode())
        writer.close()

    async def scenario():
        async with running(handler) as (proxy, port):
            reader, writer, _ = await connect(proxy, "127.0.0.1", port)
            writer.write(b"x" * 100_000)
            writer.write_eof()
            assert await reader.read() == b"100000 bytes"

    run(scenario())


def test_the_server_can_finish_sending_and_still_receive():
    async def scenario():
        received = asyncio.get_running_loop().create_future()

        async def handler(reader, writer):
            writer.write(b"bye")
            writer.write_eof()
            received.set_result(await reader.read())
            writer.close()

        async with running(handler) as (proxy, port):
            reader, writer, _ = await connect(proxy, "127.0.0.1", port)
            assert await reader.read() == b"bye"
            writer.write(b"one more thing")
            writer.write_eof()
            assert await received == b"one more thing"

    run(scenario())


def test_a_slow_client_slows_the_server_down():
    async def scenario():
        sent = 0

        async def handler(_reader, writer):
            nonlocal sent
            with contextlib.suppress(OSError):
                for _ in range(1000):
                    writer.write(bytes(65536))
                    await writer.drain()
                    sent += 65536

        async with running(handler) as (proxy, port):
            _, writer, _ = await connect(proxy, "127.0.0.1", port)
            await asyncio.sleep(0.7)
            assert sent < 40_000_000, "the proxy keeps the whole download in memory"
            writer.transport.abort()

    run(scenario())


def test_a_large_download_arrives_whole():
    data = bytes(range(256)) * 20_000

    async def handler(_reader, writer):
        writer.write(data)
        writer.close()

    async def scenario():
        async with running(handler) as (proxy, port):
            reader, writer, _ = await connect(proxy, "127.0.0.1", port)
            assert await reader.read() == data
            writer.close()

    run(scenario())


def test_error_replies():
    async def scenario():
        async with running(connect_timeout=3) as (proxy, port):
            reader, _, reply = await connect(proxy, "127.0.0.1", free_port())
            assert reply == (REFUSED, "0.0.0.0", 0)
            assert await reader.read() == b""
            assert (await connect(proxy, "no-such-name.invalid", port))[2][0] == NO_HOST

            for message, code in (
                (request("127.0.0.1", port, command=2), BAD_COMMAND),
                (bytes([5, 1, 0, 9, 1, 1, 1]), BAD_ADDRESS),
            ):
                reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
                writer.write(bytes([5, 1, 0]))
                await reader.readexactly(2)
                writer.write(message)
                assert (await read_reply(reader))[0] == code
                assert await reader.read() == b""

    run(scenario())


def test_a_slow_connection_is_given_up(monkeypatch):
    async def never(*_args, **_kwargs):
        await asyncio.sleep(60)

    async def scenario():
        async with running(connect_timeout=0.1) as (proxy, port):
            reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
            monkeypatch.setattr(asyncio, "open_connection", never)
            monkeypatch.setattr(asyncio.get_running_loop(), "create_connection", never)
            writer.write(bytes([5, 1, 0]) + request("127.0.0.1", port))
            await reader.readexactly(2)
            assert (await read_reply(reader))[0] == NO_HOST
            monkeypatch.undo()

    run(scenario())


def test_no_acceptable_method():
    async def scenario():
        async with running() as (proxy, _):
            reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
            writer.write(bytes([5, 1, 2]))
            assert await reader.read() == bytes([5, 0xFF])

    run(scenario())


def test_strangers_do_not_disturb():
    async def scenario():
        async with running() as (proxy, port):
            reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
            writer.write(b"GET / HTTP/1.1")
            with contextlib.suppress(ConnectionResetError):
                assert await reader.read() == b""
            for start in (b"", bytes([5]), bytes([5, 1, 0]), bytes([5, 1, 0, 5, 1])):
                _, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
                writer.write(start)
                writer.close()
            silent = [await asyncio.open_connection("127.0.0.1", proxy.port) for _ in range(20)]
            reader, writer, (code, *_) = await connect(proxy, "127.0.0.1", port, b"hello")
            assert (code, await reader.readexactly(5)) == (OK, b"hello")
            for _, writer in silent:
                writer.close()

    run(scenario())


def test_when_the_client_breaks_the_server_is_closed():
    async def scenario():
        ended = asyncio.Event()

        async def handler(reader, writer):
            with contextlib.suppress(OSError):
                await reader.read()
            ended.set()
            writer.close()

        async with running(handler) as (proxy, port):
            _, writer, _ = await connect(proxy, "127.0.0.1", port)
            writer.transport.get_extra_info("socket").setsockopt(
                socket.SOL_SOCKET, socket.SO_LINGER, b"\1\0\0\0\0\0\0\0"
            )
            writer.transport.abort()
            await asyncio.wait_for(ended.wait(), 3)

    run(scenario())
