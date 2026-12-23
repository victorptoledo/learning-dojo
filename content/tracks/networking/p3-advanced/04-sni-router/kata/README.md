# SNI Router

One public address, forty websites, and TLS that must reach each backend still encrypted. How
does the load balancer know which site a connection is for? It reads the **first message** of the
handshake, the ClientHello, which is not encrypted, and routes on the server name in it (SNI).
Write that in `clienthello.py`. `Hello` and `Incomplete` are given.

## 1. `parse(data) -> Hello`

`data` is what has arrived on the connection so far. Three outcomes:

- the `Hello`: `sni` (lower case, or `None`), `alpn` (a tuple of protocol names) and `versions`
  (a tuple of 16-bit numbers, such as `0x0304` for TLS 1.3);
- `Incomplete` is raised when the bytes are right so far but more are needed. TCP is a stream: a
  ClientHello may arrive in pieces;
- `ValueError` when this is not a TLS ClientHello. Decide **as early as the bytes allow**:
  `b"GET / HTTP/1.1"` is wrong from its first byte, so never answer `Incomplete` for it.

All numbers are big-endian. The layers:

| Layer | Bytes |
| --- | --- |
| Record | type `22` (1 byte), version (2; the first byte is `3`), length (2; 1 to 16384), then that many bytes of handshake data |
| Handshake | type `1` (1 byte), length (3), then the ClientHello |
| ClientHello | version (2), random (32), session id (1-byte length + data), cipher suites (2-byte length + data), compression methods (1-byte length + data), extensions (2-byte length + data) |
| Extension | type (2), length (2), data |

A large ClientHello may be **split over several records**: join their data until you have the
whole handshake message. A handshake length over 65536 is a `ValueError`. Extensions may be
missing altogether.

| Extension | Data |
| --- | --- |
| `0` server_name | 2-byte list length, then entries: type (1; `0` is a host name), 2-byte length, name |
| `16` ALPN | 2-byte list length, then entries: 1-byte length, name |
| `43` supported_versions | 1-byte list length, then 2-byte versions |

Skip the other extensions. Without `supported_versions`, `versions` holds only the ClientHello's
own version. Once the message is complete, a length that points outside its container is a
`ValueError`.

## 2. `choose(hello, routes, default=None) -> str | None`

`routes` maps a host name to a backend. In order: the exact name; then a wildcard for the first
label, so `*.example.com` matches `api.example.com` but not `example.com` nor
`a.b.example.com`; then `default` (also when there is no SNI). The keys of `routes` may be in any
case.

There are 3 tests in `tests/test_visible.py` and more hidden ones. `tests/hellogen.py` builds
ClientHellos by hand, and also gets real ones from Python's own `ssl` module.
