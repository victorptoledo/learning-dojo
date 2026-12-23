from ipaddress import IPv4Address

import pytest
from dhcp import (
    ACK, ANY, DECLINE, DISCOVER, DNS, INFORM, LEASE_TIME, MASK, NAK, OFFER, PARAMETERS, RELEASE,
    REQUEST, REQUESTED, ROUTER, SERVER_ID, T1, T2, TEXT, TYPE, Message, Pool, Scope, Server,
    decode, destination, encode,
)  # fmt: skip

A, B, C = (f"02:00:00:00:00:0{n}" for n in range(1, 4))
ME, OTHER = IPv4Address("10.0.0.2"), IPv4Address("10.0.0.3")
RELAY = IPv4Address("10.9.0.1")


class Office:
    def __init__(self):
        self.now = 1000
        near = Pool("10.0.0.0/24", "10.0.0.10", "10.0.0.11", lease=1000, reservations={C: "10.0.0.50"})
        far = Pool("10.9.0.0/24", "10.9.0.10", "10.9.0.20", lease=101)
        self.scopes = [
            Scope(near, IPv4Address("10.0.0.1"), [IPv4Address("10.0.0.53"), IPv4Address("9.9.9.9")]),
            Scope(far, RELAY, []),
        ]
        self.server = Server("10.0.0.2", self.scopes, lambda: self.now)

    def send(self, kind, mac=A, xid=77, params=None, wanted=None, server=None, **fields):
        options = {TYPE: bytes([kind])}
        if params is not None:
            options[PARAMETERS] = bytes(params)
        if wanted:
            options[REQUESTED] = IPv4Address(wanted).packed
        if server:
            options[SERVER_ID] = server.packed
        fields = {k: IPv4Address(v) if k.endswith("addr") else v for k, v in fields.items()}
        reply = self.server.handle(decode(encode(Message(1, xid, mac, options, **fields))))
        assert reply is None or decode(encode(reply)) == reply
        return reply

    def join(self, mac=A, **fields):
        ip = self.send(DISCOVER, mac, **fields).yiaddr
        return self.send(REQUEST, mac, wanted=ip, server=ME, **fields)


@pytest.fixture
def office():
    return Office()


def kind(reply):
    return reply.options[TYPE][0]


def test_discover_gets_an_offer(office):
    reply = office.send(DISCOVER, xid=5)
    assert (reply.op, reply.xid, reply.mac, kind(reply)) == (2, 5, A, OFFER)
    assert reply.yiaddr == IPv4Address("10.0.0.10")
    assert reply.options == {
        TYPE: b"\x02",
        SERVER_ID: ME.packed,
        LEASE_TIME: (1000).to_bytes(4),
        T1: (500).to_bytes(4),
        T2: (875).to_bytes(4),
        MASK: bytes([255, 255, 255, 0]),
        ROUTER: bytes([10, 0, 0, 1]),
        DNS: bytes([10, 0, 0, 53, 9, 9, 9, 9]),
    }
    assert office.scopes[0].pool.active(office.now) == []


def test_request_gets_an_ack_and_the_lease(office):
    reply = office.join()
    assert (kind(reply), reply.yiaddr) == (ACK, IPv4Address("10.0.0.10"))
    assert [x.mac for x in office.scopes[0].pool.active(office.now)] == [A]


def test_only_the_parameters_that_were_asked_for(office):
    reply = office.send(DISCOVER, params=[MASK, 15])
    assert MASK in reply.options
    assert not {ROUTER, DNS} & set(reply.options)
    assert LEASE_TIME in reply.options


def test_no_dns_option_without_servers(office):
    assert DNS not in office.join(giaddr=RELAY).options


def test_no_offer_when_the_pool_is_full(office):
    office.join(A)
    office.join(B)
    assert office.send(DISCOVER, "02:00:00:00:00:99") is None


def test_the_wanted_address_in_a_discover(office):
    assert office.send(DISCOVER, wanted="10.0.0.11").yiaddr == IPv4Address("10.0.0.11")


def test_the_client_chose_another_server(office):
    office.send(DISCOVER)
    assert office.send(REQUEST, wanted="10.0.0.10", server=OTHER) is None
    assert office.scopes[0].pool.active(office.now) == []


def test_a_taken_address_is_a_nak(office):
    office.join(A)
    reply = office.send(REQUEST, B, wanted="10.0.0.10", server=ME)
    assert kind(reply) == NAK
    assert reply.options == {TYPE: b"\x06", SERVER_ID: ME.packed, TEXT: b"address not available"}
    assert reply.yiaddr == ANY
    assert reply.broadcast is False


def test_restart_with_a_known_lease(office):
    office.join()
    office.now += 900
    reply = office.send(REQUEST, wanted="10.0.0.10")
    assert kind(reply) == ACK
    assert office.scopes[0].pool.active(office.now)[0].expires == office.now + 1000


def test_restart_of_an_unknown_client_is_silence(office):
    assert office.send(REQUEST, wanted="10.0.0.10") is None


def test_restart_with_a_reservation(office):
    assert kind(office.send(REQUEST, C, wanted="10.0.0.50")) == ACK
    assert kind(office.send(REQUEST, C, wanted="10.0.0.10")) == NAK


def test_restart_in_another_network_is_a_nak_even_if_unknown(office):
    reply = office.send(REQUEST, wanted="192.168.1.5")
    assert (kind(reply), reply.options[TEXT]) == (NAK, b"wrong network")


def test_renewal(office):
    office.join()
    office.now += 500
    reply = office.send(REQUEST, ciaddr="10.0.0.10")
    assert (kind(reply), reply.ciaddr, reply.yiaddr) == (ACK, *[IPv4Address("10.0.0.10")] * 2)
    assert destination(reply) == (IPv4Address("10.0.0.10"), 68)


def test_renewal_of_an_address_that_now_belongs_to_another(office):
    office.join()
    office.now += 2000
    office.scopes[0].pool.commit(B, IPv4Address("10.0.0.10"), office.now)
    reply = office.send(REQUEST, ciaddr="10.0.0.10")
    assert kind(reply) == NAK
    assert destination(reply) == (IPv4Address("255.255.255.255"), 68)


def test_a_request_for_nothing(office):
    assert office.send(REQUEST) is None
    assert office.send(REQUEST, server=ME) is None


def test_release_and_decline_are_silent(office):
    office.join()
    assert office.send(RELEASE, ciaddr="10.0.0.10", server=OTHER) is None
    assert len(office.scopes[0].pool.active(office.now)) == 1
    assert office.send(RELEASE, ciaddr="10.0.0.10", server=ME) is None
    assert office.scopes[0].pool.active(office.now) == []
    office.join()
    assert office.send(DECLINE, wanted="10.0.0.10", server=ME) is None
    assert office.send(DISCOVER).yiaddr == IPv4Address("10.0.0.11")


def test_release_from_another_network_needs_no_relay(office):
    office.join(giaddr=RELAY)
    office.send(RELEASE, ciaddr="10.9.0.10", server=ME)
    assert office.scopes[1].pool.active(office.now) == []


def test_inform(office):
    reply = office.send(INFORM, ciaddr="10.0.0.77")
    assert (kind(reply), reply.yiaddr, reply.ciaddr) == (ACK, ANY, IPv4Address("10.0.0.77"))
    assert not {LEASE_TIME, T1, T2} & set(reply.options)
    assert ROUTER in reply.options


def test_a_relay_chooses_the_scope(office):
    reply = office.join(giaddr=RELAY)
    assert reply.yiaddr == IPv4Address("10.9.0.10")
    assert reply.giaddr == RELAY
    assert destination(reply) == (RELAY, 67)
    assert [int.from_bytes(reply.options[c]) for c in (LEASE_TIME, T1, T2)] == [101, 50, 88]
    assert office.send(DISCOVER, giaddr="172.16.0.1") is None


def test_a_nak_through_a_relay_is_broadcast(office):
    reply = office.send(REQUEST, wanted="10.0.0.10", giaddr=RELAY)
    assert (kind(reply), reply.broadcast, destination(reply)) == (NAK, True, (RELAY, 67))


def test_broadcast_flag_and_destination(office):
    reply = office.send(DISCOVER, broadcast=True)
    assert reply.broadcast is True
    assert destination(reply) == (IPv4Address("255.255.255.255"), 68)


@pytest.mark.parametrize(
    "options",
    [{}, {TYPE: b""}, {TYPE: b"\x01\x01"}, {TYPE: b"\x63"}, {TYPE: b"\x02"},
     {TYPE: b"\x01", REQUESTED: b"\x0a"}, {TYPE: b"\x03", SERVER_ID: b"\x0a\0"}],
)  # fmt: skip
def test_strange_messages_are_ignored(office, options):
    assert office.server.handle(Message(1, 1, A, options)) is None


def test_messages_of_servers_are_ignored(office):
    assert office.server.handle(Message(2, 1, A, {TYPE: b"\x01"})) is None
