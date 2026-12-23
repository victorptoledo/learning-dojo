Write the server. Copy these to your file:

```python
DISCOVER, OFFER, REQUEST, DECLINE, ACK, NAK, RELEASE, INFORM = range(1, 9)


@dataclass
class Scope:
    """A pool and what its clients must know."""

    pool: Pool
    router: IPv4Address
    dns: list[IPv4Address]
```

`Server(address, scopes, clock)` has `handle(request) -> Message | None`. `None` means silence, which is an answer too: another server may
know better.

**Which scope?** Broadcasts do not cross routers, so in other networks a *relay agent* forwards them, with its own address in `giaddr`. Use the scope whose network contains `giaddr`, or the server's own
address when `giaddr` is `ANY`. Without one: silence. Be silent also for messages with `op` 2, with no valid type (one byte), with an unknown type, or when option 50 or 54 is not 4 bytes long.

| Message | Do |
| --- | --- |
| DISCOVER | `offer`, with option 50 as the wanted address. Reply OFFER, or silence if there is none |
| REQUEST | see below |
| DECLINE | `decline` the address in option 50, if option 54 is this server. Silence |
| RELEASE | `release` `ciaddr` in the scope that contains it, if option 54 is this server. Silence |
| INFORM | the client has an address and only wants the rest: ACK with `yiaddr` `ANY` and no times |

**REQUEST** has three uses. The address is option 50, or else `ciaddr`; with neither, silence.

- With option 54 (*server id*), the client chose an offer. If it is not this server's, silence.
- Without option 54 but with option 50, the client has restarted and asks for its old address. If it has no active lease here and no reservation: silence.
- With only `ciaddr`, it renews.

In all of them, in this order after the check of option 54: an address outside the scope's network is a NAK with the text `wrong network` (the laptop was carried to another
office); then the silence for unknown clients; then `commit`: ACK, or a NAK with `address not available`.

**Replies** have `op` 2 and the same `xid`, `mac` and `giaddr`. Options:

- always 53 (type) and 54 (this server's address);
- OFFER and ACK for a REQUEST: 51 with the lease time, 58 with half of it and 59 with 7/8, rounded down (when to renew, and when to ask any server), as 4-byte numbers;
- OFFER and ACK: 1 (mask), 3 (router) and 6 (DNS servers, one after the other; omit it if there are none). If the client sent option 55, a list of codes, include only those of the three that it asked for;
- NAK: 56 with the text.

`yiaddr` is the address given. An ACK repeats the request's `ciaddr`; other replies leave it as `ANY`. The broadcast flag is copied from the request, and is always set in a NAK with a `giaddr`.

**`destination(reply) -> (address, port)`**: to `giaddr`, port 67, if there is one; otherwise, except for a NAK, to `ciaddr`, port 68, if there is one; otherwise to `255.255.255.255`, port 68: how
else would you reach a machine that has no address yet?
