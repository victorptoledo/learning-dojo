"""A DHCP server: who gets which address, the messages on the wire, and the conversation."""

from dataclasses import dataclass
from ipaddress import IPv4Address, IPv4Network

OFFER_HOLD = 60  # seconds that an offered address is kept for the client


@dataclass(frozen=True)
class Lease:
    mac: str
    ip: IPv4Address
    expires: int


class Pool:
    """The addresses of one network. MAC addresses are lower case, with colons."""

    def __init__(self, network, first, last, lease=3600, reservations=None):
        """Texts, except `lease` (seconds) and `reservations`, a dict of MAC address to address."""
        raise NotImplementedError("todo: check the arguments and prepare the state")

    def offer(self, mac, now, wanted=None):
        """The address to offer (kept for OFFER_HOLD seconds), or None if there is none."""
        raise NotImplementedError("todo: choose an address in the order of the README")

    def commit(self, mac, ip, now):
        """Give or renew the lease. None if the client may not have that address."""
        raise NotImplementedError("todo: check that the client may have it and store the lease")

    def release(self, mac, ip, now):
        """The client gives the address back. Ignored if it is not the owner."""
        raise NotImplementedError("todo: end the lease now, but remember who had it")

    def decline(self, mac, ip, now):
        """The client found somebody else using the address. Do not give it for one lease time."""
        raise NotImplementedError("todo: only the client that holds the address may decline it")

    def active(self, now):
        """The leases that have not expired, by address."""
        raise NotImplementedError("todo: list them")
