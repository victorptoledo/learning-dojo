SOCKS5 is a short conversation before the real data. Write its messages as functions that receive all the bytes so far. TCP is a stream, so a message can arrive in pieces, or together with the next
one. Each `parse_` function returns `None` when it needs more bytes, or a pair: the result, and **how many bytes** it used.

| Name | Message |
| --- | --- |
| `parse_greeting(data)` | version 5, the number of methods, the methods (one byte each) → list of numbers |
| `choose_method(methods, password)` | `PASSWORD` if the proxy asks for a password, else `NO_AUTH`; `NO_METHOD` if the client does not offer that one |
| `parse_password(data)` | version **1**, length and user, length and password, in UTF-8 → `(user, password)` |
| `parse_request(data)` | version 5, command, a zero, address type, address, port (2 bytes, big-endian) → `Request` |
| `encode_reply(code, host="0.0.0.0", port=0)` | version 5, code, a zero, address type, address, port → bytes |

- Address types: 1 is IPv4 (4 bytes), 4 is IPv6 (16 bytes) and 3 is a name (a length byte and the name, in ASCII). `Request.host` is text: the address as `ipaddress` writes it, or the name in lower case without a final dot.
- A wrong version is a `ValueError`, as soon as the first byte is there. So are an empty name, one with spaces or control characters, and text that cannot be decoded (`UnicodeDecodeError` is a `ValueError`).
- An unknown address type is `SocksError(BAD_ADDRESS)`: the protocol has an answer for it. Nothing can be known before there are 5 bytes, so return `None` until then.
- `parse_request` accepts any command; the relay will decide.
- `host` in `encode_reply` is always an address, and its type follows from it.
