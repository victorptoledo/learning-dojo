Write `encode(message) -> bytes` and `decode(data) -> Message`. Copy this class and these names to your file:

```python
ANY = IPv4Address("0.0.0.0")
MASK, ROUTER, DNS, HOSTNAME, REQUESTED, LEASE_TIME, TYPE, SERVER_ID, PARAMETERS, TEXT, T1, T2 = (
    1, 3, 6, 12, 50, 51, 53, 54, 55, 56, 58, 59,
)


@dataclass
class Message:
    op: int  # 1 from a client, 2 from a server
    xid: int
    mac: str
    options: dict[int, bytes]
    ciaddr: IPv4Address = ANY  # the address that the client already uses
    yiaddr: IPv4Address = ANY  # "your" address: what the server gives
    siaddr: IPv4Address = ANY
    giaddr: IPv4Address = ANY  # the relay agent
    broadcast: bool = False
    hops: int = 0
    secs: int = 0
```

The format, big-endian, comes from BOOTP (1985):

| Bytes | Field |
| --- | --- |
| 1, 1, 1, 1 | `op`, hardware type (1, Ethernet), hardware length (6), `hops` |
| 4, 2, 2 | `xid`, `secs`, flags (`0x8000` is broadcast; ignore the other bits) |
| 4 × 4 | `ciaddr`, `yiaddr`, `siaddr`, `giaddr` |
| 16 | hardware address, padded with zeros |
| 64, 128 | server name and boot file: write zeros, and ignore them when reading |
| 4 | the *magic cookie*: 99, 130, 83, 99 |
| the rest | the options |

An **option** is a code, a length and a value. Code 0 is one byte of padding, and code 255 ends the list. A value longer than 255 bytes is written as several options with
the same code, and a reader joins them (RFC 3396).

- `encode` keeps the order of the dict, and fills with zeros up to 300 bytes, because old relays drop shorter messages. A code that is not between 1 and 254 is a `ValueError`.
- `decode` raises `ValueError` for: too few bytes, another cookie, an `op` that is not 1 or 2, hardware that is not Ethernet, an option that runs past the end, and options without the
  final 255. It must never raise anything else: these bytes come from strangers.
