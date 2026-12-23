# Flow Doctor

You ran `tcpdump` on the client and have one TCP connection in a text file. Experienced engineers
read the diagnosis in it within seconds. Write what they look for in `flowdoctor.py`. The capture
was taken **at the client**, and its lines look like this (relative sequence numbers, time in
seconds):

```text
0.000000 IP 10.0.0.5.51000 > 203.0.113.9.443: Flags [S], seq 0, win 64240, options [mss 1460], length 0
0.040000 IP 203.0.113.9.443 > 10.0.0.5.51000: Flags [S.], seq 0, ack 1, win 65535, options [mss 1460], length 0
0.040100 IP 10.0.0.5.51000 > 203.0.113.9.443: Flags [.], ack 1, win 502, length 0
0.041000 IP 10.0.0.5.51000 > 203.0.113.9.443: Flags [P.], seq 1:518, ack 1, win 502, length 517
```

`Segment` and `Diagnosis` are given.

## 1. `parse(text) -> list[Segment]`

One `Segment` per line that matches; ignore blank lines and any other line. Addresses are IPv4 and
the last number after a dot is the port. `flags` is the text between the brackets. `seq` is the first
sequence number (`None` when the line has none), `ack` and `mss` are `None` when missing, and
`length` is the number at the end.

## 2. `summary(segments) -> dict`

The client is the sender of the first segment. Return:

- `rtt`: seconds from the client's **last** SYN before the SYN-ACK to the first SYN-ACK (`[S.]`), rounded to 6
  decimals, or `None` when there is none;
- `client_retransmissions` and `server_retransmissions`: segments that repeat one already seen from
  the same side: the same `seq` and `length`, with either data (`length > 0`) or `S` in the flags;
- `client_bytes` and `server_bytes`: data bytes, counting retransmitted segments once.

## 3. `diagnose(segments) -> Diagnosis`

The **first** row that applies. `detail` is free text for a person; the tests only read `verdict`.

| `verdict` | Evidence |
| --- | --- |
| `no answer` | nothing at all from the server |
| `refused` | the server answered the SYN with an `R` and no SYN-ACK was ever seen |
| `black hole` | the handshake completed, and one side sent the same data segment **3 or more times** (the original and 2 or more repeats) without the other side ever acknowledging it, **and** that segment is bigger than any segment of that side that *was* acknowledged |
| `stalled` | as above, but the size rule does not hold: even small data goes unanswered |
| `receiver full` | the server or the client announced `win 0` in a segment without `R`, after the handshake |
| `reset` | an `R` from either side after the handshake |
| `lossy` | the retransmissions of both sides are more than 2% of all data segments sent |
| `slow server` | the longest wait between a client data segment and the **next data segment** of the server is over 1 second **and** over 10 times the `rtt` |
| `healthy` | none of the above |

A data segment is acknowledged when the other side later sends an `ack` of at least `seq + length`.
"After the handshake" means after the first SYN-ACK. If no acknowledged segment exists, any size is
"bigger". An empty list is a `ValueError`.

There are 3 tests in `tests/test_visible.py` and more hidden ones. `tests/tracegen.py` writes the
captures.
