# UDP and TCP: Ports, Connections and States

IP carries a packet to a machine. The transport layer answers the next questions: *which program* on
that machine, and *did everything arrive*?

## Ports and the 4-tuple

A **port** is a 16-bit number. A server listens on a known one (443 for HTTPS, 5432 for PostgreSQL); the
client gets a temporary one from the system, the **ephemeral** port (32768 to 60999 on Linux). A TCP
connection is identified by four values:

```text
(client IP, client port, server IP, server port)
(10.0.0.5,  51000,       203.0.113.9, 443)
```

So one server port can hold hundreds of thousands of connections. The limit is on the other side: one client
address has some 28,000 ephemeral ports **for each destination address and port**. A proxy that opens a new
connection per request can use them all.

## UDP: a message and good luck

UDP adds 8 bytes: two ports, a length and a checksum. No connection, no order, no retries. One `send`
is one datagram: it arrives whole, or not at all. Choose it when:

- a question and its answer fit in one packet each (**DNS**);
- late data is worthless (**voice, video, games**);
- you build something better on top (**QUIC**, the transport of HTTP/3, and WireGuard).

The program must then deal with loss, order and speed by itself. Two warnings: keep datagrams under about
1200 bytes to avoid fragmentation, and never answer a small question from an unknown address with a huge
reply, because source addresses can be forged and you become an *amplifier* in someone's attack.

## TCP: a stream of bytes

TCP gives each program the illusion of a pipe: what you write at one end comes out at the other, complete
and in order. It is a stream of **bytes**, with no message limits:

> [!WARNING]
> Two `write` calls may arrive in one `read`, and one `write` may arrive in three. A protocol over TCP needs its own
> framing: a length in front (as in DNS over TCP and TLS) or a delimiter (as in HTTP headers).

### Opening

```text
client                              server
  | ---- SYN, seq=x --------------->  |   SYN_RECV
  | <--- SYN-ACK, seq=y, ack=x+1 ---  |
  | ---- ACK, ack=y+1 ------------->  |   ESTABLISHED
```

It costs one round trip before the first byte. The initial numbers are random, so that an outsider cannot
inject data. The two sides also exchange options here: the **MSS** (largest segment, usually 1460), window scaling and selective
acknowledgements. Connections waiting for `accept()` sit in the **listen backlog**; when it is full, new SYNs are dropped
and clients see slow connections or timeouts. A SYN with no program behind the port gets a **RST** at once.

### Closing

Each direction closes separately, with a FIN and its ACK:

- The side that closes **first** ends in **TIME_WAIT** for 60 seconds on Linux. It makes sure that the last ACK
  arrived and that old packets do not enter a new connection with the same 4-tuple. It is healthy.
- The side that receives the FIN goes to **CLOSE_WAIT** until its program calls `close()`. If these pile up, the
  program is leaking sockets: it is always a bug in *that* program.
- A **RST** ends everything immediately. It appears when a program crashes, closes with unread data, or gets a segment for a connection that no
  longer exists.

## The states in `ss`

| State | Meaning | Many of them mean |
| --- | --- | --- |
| `LISTEN` | waiting for connections | |
| `SYN-SENT` | SYN sent, no answer | a firewall drops them, or the host is down |
| `SYN-RECV` | SYN received, waiting for the ACK | a SYN flood, or a broken return path |
| `ESTAB` | open | normal; check that you close them |
| `CLOSE-WAIT` | the other side closed, we did not | a leak in this program |
| `TIME-WAIT` | we closed first | no connection reuse |

## Three errors, three stories

| What you see | What happened on the wire | Where to look |
| --- | --- | --- |
| connection **refused** | SYN out, RST back | the host is alive, and the service is stopped, on another port or bound to another address |
| connection **timed out** | SYN out, silence | firewall, security group, wrong route, host down |
| connection **reset** | it was open, then a RST | a crash, a proxy or firewall that forgot the connection, a protocol mismatch |

**Always set timeouts**: one for connecting (a few seconds) and one for waiting for data. TCP itself may
wait minutes before giving up, and an idle connection whose other end has vanished looks perfectly healthy. *Keepalive*
packets find out, but by default Linux sends the first after two hours: shorten it, or use the heartbeats of your protocol.

## Summary

- Ports identify programs; a TCP connection is a 4-tuple.
- UDP sends independent messages; TCP is an ordered byte stream that needs framing.
- The handshake costs a round trip; the first to close keeps TIME_WAIT; CLOSE_WAIT is a leak.
- Refused is an answer, a timeout is silence, a reset is an interruption.

## Further reading

- RFC 9293, "Transmission Control Protocol": <https://www.rfc-editor.org/rfc/rfc9293>
- RFC 768, "User Datagram Protocol", and RFC 8085, "UDP Usage Guidelines": <https://www.rfc-editor.org/rfc/rfc8085>
- Linux `tcp(7)`: <https://man7.org/linux/man-pages/man7/tcp.7.html> and `ss(8)`: <https://man7.org/linux/man-pages/man8/ss.8.html>
- Vincent Bernat, "Coping with the TCP TIME-WAIT state on busy Linux servers": <https://vincent.bernat.ch/en/blog/2014-tcp-time-wait-state-linux>
- Beej's Guide to Network Programming: <https://beej.us/guide/bgnet/>
