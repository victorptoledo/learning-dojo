import asyncio
import selectors

import pytest
from race import AllFailed, connect, order


class FastSelector(selectors.DefaultSelector):
    """Does not wait: it moves the clock of the loop."""

    loop = None

    def select(self, timeout=None):
        if timeout:
            self.loop.now += timeout
        return super().select(0)


class FastLoop(asyncio.SelectorEventLoop):
    def __init__(self):
        self.now = 0.0
        selector = FastSelector()
        selector.loop = self
        super().__init__(selector)

    def time(self):
        return self.now


class Connection:
    def __init__(self, address):
        self.address = address
        self.closed = False

    def close(self):
        self.closed = True


class Net:
    """'a': (2.0, True) means: a is ready after 2 seconds. False: it fails then."""

    def __init__(self, **servers):
        self.servers = servers
        self.log = []
        self.made = []

    async def open(self, address):
        now = asyncio.get_running_loop().time
        seconds, good = self.servers[address]
        self.log.append(f"{address} {now():.2f}")
        try:
            await asyncio.sleep(seconds)
        except asyncio.CancelledError:
            self.log.append(f"{address} cancelled")
            if good == "stubborn":
                self.made.append(Connection(address))
                return self.made[-1]
            raise
        if not good:
            raise ConnectionRefusedError(f"{address} refused")
        self.made.append(Connection(address))
        return self.made[-1]

    def connect(self, *addresses, **options):
        async def main():
            won = await connect(list(addresses), self.open, **options)
            return won, asyncio.get_running_loop().time(), len(asyncio.all_tasks())

        with asyncio.Runner(loop_factory=FastLoop) as runner:
            won, self.seconds, tasks = runner.run(main())
        assert tasks == 1, "something is still running"
        return won


def test_taking_turns():
    assert order(["1.1.1.1", "2.2.2.2", "::1", "3.3.3.3"]) == ["1.1.1.1", "::1", "2.2.2.2", "3.3.3.3"]
    assert order(["::1", "::2", "::3", "1.1.1.1", "::1"]) == ["::1", "1.1.1.1", "::2", "::3"]
    assert order([]) == []


def test_the_first_one_is_fast():
    net = Net(a=(0.1, True), b=(0, True))
    assert net.connect("a", "b").address == "a"
    assert net.log == ["a 0.00"]


def test_the_next_one_begins_after_the_delay():
    net = Net(a=(5, True), b=(5, True), c=(0.1, True), d=(0, True))
    won = net.connect("a", "b", "c", "d")
    assert (won.address, won.failed) == ("c", {})
    assert net.log == ["a 0.00", "b 0.25", "c 0.50", "a cancelled", "b cancelled"]
    assert net.seconds == pytest.approx(0.6)


def test_a_slow_first_one_can_still_win():
    net = Net(a=(0.4, True), b=(1, True))
    assert net.connect("a", "b").address == "a"
    assert net.seconds == pytest.approx(0.4)


def test_a_failure_starts_the_next_at_once():
    net = Net(a=(0.1, False), b=(0.05, False), c=(0.1, True))
    won = net.connect("a", "b", "c")
    assert net.log == ["a 0.00", "b 0.10", "c 0.15"]
    assert won.failed == {"a": "a refused", "b": "b refused"}


def test_an_older_failure_changes_nothing():
    net = Net(a=(0.3, False), b=(9, True), c=(0.1, True))
    assert net.connect("a", "b", "c").failed == {"a": "a refused"}
    assert net.log[:3] == ["a 0.00", "b 0.25", "c 0.50"]


def test_all_fail():
    net = Net(a=(0.6, False), b=(0.1, False))
    with pytest.raises(AllFailed) as error:
        net.connect("a", "b")
    assert list(error.value.failed.items()) == [("a", "a refused"), ("b", "b refused")]
    with pytest.raises(AllFailed):
        net.connect()


def test_too_long():
    net = Net(a=(99, True), b=(99, True))
    with pytest.raises(TimeoutError):
        net.connect("a", "b", limit=2)
    assert net.log == ["a 0.00", "b 0.25", "a cancelled", "b cancelled"]


def test_two_connections_and_one_is_closed():
    net = Net(a=(5, "stubborn"), b=(0.1, True))
    won = net.connect("a", "b")
    assert won.connection.address == "b"
    assert not won.connection.closed
    assert [c.closed for c in net.made if c.address == "a"] == [True]


def test_another_delay():
    net = Net(a=(5, True), b=(0.1, True))
    net.connect("a", "b", delay=1)
    assert net.log[1] == "b 1.00"
