import pytest
from tunnel import Link, Result, diagnose, discover, efficiency, inner_mtu, mss, send

A, B, C = Link("a", 1500), Link("b", 1400), Link("c", 1300)
WALL = Link("wall", 1300, icmp=False)


def test_envelopes():
    assert inner_mtu(1500) == 1500
    assert inner_mtu(1500, ["ipv4", "gre"]) == 1476
    assert inner_mtu(1500, ["ipv4", "udp", "vxlan", "ethernet"]) == 1450
    assert inner_mtu(1500, ["ipv6", "udp", "wireguard"], ["ipv4", "udp", "vxlan", "ethernet"]) == 1370
    with pytest.raises(KeyError):
        inner_mtu(1500, ["magic"])


def test_real_data():
    assert mss(1500) == 1460
    assert mss(1500, "ipv6") == 1440
    assert efficiency(1500) == pytest.approx(1460 / 1500)
    assert efficiency(9000, ["ipv4", "udp", "wireguard"], ip="ipv6") == pytest.approx(8880 / 9000)


def test_with_df():
    assert send([A, B], 1400) == Result("delivered", pieces=1)
    assert send([A, B, C], 1401) == Result("too large", at="b", mtu=1400)
    assert send([A, WALL], 1301) == Result("lost", at="wall")
    assert send([], 9999) == Result("delivered", pieces=1)


@pytest.mark.parametrize(
    ("size", "mtus", "pieces"),
    [
        (1500, [1500], 1),
        (1500, [1499], 2),
        (4000, [1500], 3),
        (2980, [1500], 2),
        (2981, [1500], 3),
        # 100 bytes: room for 80, but not for 81 in a piece that is not the last one.
        (180, [100], 2),
        (181, [100], 3),
        # 103 bytes: 83 of data, but only 80 in a piece that has others behind it.
        (183, [103], 2),
        (184, [103], 3),
        (1500, [1000, 600], 3),
        (1500, [600, 1000], 3),
        (1500, [1000, 500], 5),
    ],
)
def test_cutting(size, mtus, pieces):
    path = [Link(str(i), mtu, icmp=False) for i, mtu in enumerate(mtus)]
    assert send(path, size, df=False) == Result("delivered", pieces=pieces)


def test_finding_the_size():
    assert discover([A, B, C], 1500) == 1300
    assert discover([C, B, A], 1200) == 1200
    assert discover([A, B, WALL], 1500) is None
    assert discover([A, C, WALL], 1500) == 1300


def test_the_ticket():
    assert diagnose([A], 1460) == "ok"
    assert diagnose([A, B], 1460) == "slow start"
    assert diagnose([A, B, WALL], 1460) == "large pages hang: set the mss to 1260"
    assert diagnose([A, B, WALL], 1260) == "ok"
    assert diagnose([WALL, Link("x", 1200)], 1400) == "large pages hang: set the mss to 1160"
