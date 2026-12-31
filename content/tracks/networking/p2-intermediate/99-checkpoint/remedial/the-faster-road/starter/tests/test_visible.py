import asyncio

from race import connect, order


def test_a_broken_ipv6():
    async def open(address):
        await asyncio.sleep(60 if ":" in address else 0.01)
        return f"to {address}"

    assert order(["2001:db8::1", "2001:db8::2", "192.0.2.1"]) == ["2001:db8::1", "192.0.2.1", "2001:db8::2"]
    won = asyncio.run(connect(["2001:db8::1", "192.0.2.1"], open, delay=0.05))
    assert (won.address, won.connection, won.failed) == ("192.0.2.1", "to 192.0.2.1", {})
