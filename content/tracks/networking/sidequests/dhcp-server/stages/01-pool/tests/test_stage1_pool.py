from ipaddress import IPv4Address

import pytest
from dhcp import OFFER_HOLD, Lease, Pool

A, B, C, D = (f"02:00:00:00:00:0{n}" for n in range(1, 5))


def ip(last):
    return IPv4Address(f"10.0.0.{last}")


def pool(first=10, last=12, **kwargs):
    return Pool("10.0.0.0/24", f"10.0.0.{first}", f"10.0.0.{last}", lease=100, **kwargs)


def test_the_lowest_address_goes_first():
    p = pool()
    assert [p.offer(mac, 0) for mac in (A, B, C, D)] == [ip(10), ip(11), ip(12), None]


def test_an_offer_is_repeated_and_expires():
    p = pool(last=10)
    assert p.offer(A, 0) == ip(10)
    assert p.offer(A, 5) == ip(10)
    assert p.offer(B, 5 + OFFER_HOLD - 1) is None
    assert p.offer(B, 5 + OFFER_HOLD) == ip(10)


def test_commit_makes_a_lease_and_renews_it():
    p = pool()
    assert p.commit(A, p.offer(A, 0), 1) == Lease(A, ip(10), 101)
    assert p.commit(A, ip(10), 51) == Lease(A, ip(10), 151)
    assert p.active(150) == [Lease(A, ip(10), 151)]
    assert p.active(151) == []


def test_commit_without_an_offer_is_possible_if_free():
    p = pool()
    assert p.commit(A, ip(12), 0) == Lease(A, ip(12), 100)
    assert p.commit(B, ip(12), 50) is None
    assert p.commit(B, ip(12), 100) == Lease(B, ip(12), 200)


def test_commit_refuses_addresses_offered_to_others_or_out_of_range():
    p = pool()
    p.offer(A, 0)
    assert p.commit(B, ip(10), 1) is None
    assert p.commit(B, ip(50), 1) is None


def test_a_client_gets_its_old_address_again():
    p = pool()
    p.commit(A, ip(10), 0)
    p.commit(B, ip(11), 0)
    assert p.offer(B, 500) == ip(11)
    assert p.offer(C, 500) == ip(12)


def test_an_old_address_that_someone_else_has_is_lost():
    p = pool(last=11)
    p.commit(A, ip(10), 0)
    p.commit(B, ip(10), 200)
    assert p.offer(A, 201) == ip(11)


def test_the_wanted_address_if_it_is_free():
    p = pool()
    assert p.offer(A, 0, wanted=ip(12)) == ip(12)
    assert p.offer(B, 0, wanted=ip(12)) == ip(10)
    assert p.offer(C, 0, wanted=ip(99)) == ip(11)


def test_the_old_address_comes_before_the_wanted_one():
    p = pool()
    p.commit(A, ip(11), 0)
    assert p.offer(A, 500, wanted=ip(12)) == ip(11)


def test_new_addresses_before_used_ones_and_then_the_oldest():
    p = pool()
    p.commit(A, ip(11), 0)
    p.commit(B, ip(10), 10)
    assert p.offer(C, 1000) == ip(12)
    assert p.offer(D, 1000) == ip(11)


def test_one_lease_and_one_offer_per_client():
    p = pool()
    p.commit(A, ip(10), 0)
    p.commit(A, ip(11), 0)
    assert [x.ip for x in p.active(1)] == [ip(11)]
    assert p.commit(B, ip(10), 1)


def test_reservations():
    p = pool(reservations={A: "10.0.0.11", D: "10.0.0.200"})
    assert p.offer(B, 0) == ip(10)
    assert p.offer(C, 0) == ip(12)
    assert p.offer(A, 0, wanted=ip(10)) == ip(11)
    assert p.offer(D, 0) == ip(200)
    assert p.commit(D, ip(200), 0)
    assert p.commit(A, ip(12), 0) is None
    assert p.commit(B, ip(11), 0) is None


def test_release_frees_the_address_but_remembers_it():
    p = pool(last=11)
    p.commit(A, ip(10), 0)
    p.release(B, ip(10), 5)
    assert len(p.active(5)) == 1
    p.release(A, ip(10), 5)
    assert p.active(5) == []
    assert p.offer(B, 6) == ip(11)
    assert p.offer(A, 6) == ip(10)


def test_release_of_something_unknown_is_ignored():
    p = pool()
    p.release(A, ip(10), 0)
    p.commit(A, ip(10), 0)
    p.release(A, ip(10), 500)
    p.commit(B, ip(11), 200)
    assert p.offer(C, 1000) == ip(12)
    assert p.offer(D, 1000) == ip(10)


def test_decline_puts_the_address_in_quarantine():
    p = pool(last=11)
    p.commit(A, ip(10), 0)
    p.decline(A, ip(10), 1)
    assert p.active(1) == []
    assert p.offer(A, 2) == ip(11)
    assert p.offer(B, 100) == ip(11)
    assert p.commit(C, ip(10), 100) is None
    assert p.commit(C, ip(10), 101)


def test_only_the_holder_can_decline():
    p = pool()
    p.commit(A, ip(10), 0)
    p.decline(B, ip(10), 1)
    p.decline(B, ip(11), 1)
    assert p.active(1) == [Lease(A, ip(10), 100)]
    assert p.offer(B, 1) == ip(11)


def test_an_offer_can_be_declined():
    p = pool()
    p.offer(A, 0)
    p.decline(A, ip(10), 1)
    assert p.offer(A, 2) == ip(11)


def test_active_is_in_order_of_address():
    p = pool(first=9, last=11)
    for mac, last in ((A, 11), (B, 9), (C, 10)):
        p.commit(mac, ip(last), 0)
    assert [x.ip for x in p.active(1)] == [ip(9), ip(10), ip(11)]


@pytest.mark.parametrize(
    ("first", "last", "reservations"),
    [
        ("10.0.0.0", "10.0.0.9", {}),
        ("10.0.0.9", "10.0.0.255", {}),
        ("10.0.0.9", "10.0.0.8", {}),
        ("10.0.1.1", "10.0.1.9", {}),
        ("10.0.0.1", "10.0.0.9", {A: "10.0.9.9"}),
        ("10.0.0.1", "10.0.0.9", {A: "10.0.0.5", B: "10.0.0.5"}),
    ],
)
def test_bad_pools(first, last, reservations):
    with pytest.raises(ValueError):
        Pool("10.0.0.0/24", first, last, reservations=reservations)
