# Reliability, Windows and Congestion Control

You bought a 1 Gbit/s link and the copy runs at 25 Mbit/s. Nobody is lying to you: the sender is waiting.
This lesson explains what for.

## Acknowledge, or send again

Every byte has a **sequence number**. The receiver answers with an **ACK** that says "I have everything
before this number; send me this one next". A loss shows in two ways:

- **Three duplicate ACKs.** Later segments arrive, each repeating "I still want 5001". The sender resends
  that segment at once (*fast retransmit*). Data is still flowing, so it is a cheap loss, about one RTT.
- **A timeout** (RTO). Nothing comes back at all. The sender waits, resends and starts again slowly. This is the
  expensive one: at least 200 ms on Linux, doubled at each failure.

With **selective acknowledgements** (SACK) the receiver also lists what it already has beyond the gap, so only
the holes are resent.

How long should the timer be? Too short and it resends for nothing, too long and it stalls. TCP measures the
round trip constantly and uses the smoothed average plus four times its variation. The next kata has the
formulas.

## Two limits, two reasons

The sender may have a certain number of bytes **in flight** (sent and not yet acknowledged). It is the smaller of:

| Window | Protects | Who sets it | Seen in |
| --- | --- | --- | --- |
| **receive window** (rwnd) | the receiver's memory (*flow control*) | the receiver, in each segment | `win` in tcpdump |
| **congestion window** (cwnd) | the network (*congestion control*) | the sender, by guessing | `ss -ti` |

If the receiving program reads slowly, its buffer fills and the window shrinks, down to **zero**: the sender stops.
A zero window is a slow *program*, not a slow network.

## Guessing what the network can take

Nobody tells the sender how much capacity is free, so it tries:

1. **Slow start.** Begin with 10 segments (about 14 KB) and double every round trip.
2. A loss, or a limit found before: **congestion avoidance**. Grow by about one segment per round trip.
3. **On loss, back off.** After fast retransmit, cut the window (to a half in Reno, to 70% in CUBIC) and go on. After a timeout, back to 1 segment.

```text
cwnd
 |            /|      /|      /|
 |           / |    /  |    /  |      the "sawtooth"
 |         _/  |  /    |  /    |
 |      __/    |/      |/      |/
 |  ___/
 +--slow start---- avoidance ------------> time
```

| Algorithm | Signal | Notes |
| --- | --- | --- |
| Reno | loss | the classic; the base of the theory |
| **CUBIC** | loss | default in Linux, Windows and macOS; grows with time since the last loss, better on long links |
| **BBR** | measured bandwidth and RTT | does not wait for loss; keeps queues short and tolerates random loss |

A loss is treated as congestion even when it was only bad radio. That is why a Wi-Fi link that loses 1% can
feel ten times slower. **Bufferbloat** is the opposite illness: routers with huge queues lose nothing and add seconds
of delay; active queue management (`fq_codel`, CAKE) solves it.

## The arithmetic

At most one window per round trip:

```text
throughput <= window / RTT

64 KB window, 100 ms :  65,535 x 8 / 0.1  =  5.2 Mbit/s     on any link!
```

To fill a link, the window must hold everything that fits in the pipe, the **bandwidth-delay product**:

```text
BDP = bandwidth x RTT        1 Gbit/s x 100 ms = 100 Mbit = 12.5 MB
```

Systems adjust their buffers automatically up to a maximum (`net.ipv4.tcp_rmem`, `tcp_wmem`), which may be too
low for long, fast links. With random loss there is another ceiling: the throughput falls with `MSS / (RTT x √loss)`. A long
RTT is punished twice.

## What it means for your programs

- **A new connection is slow.** 300 KB needs 5 round trips of slow start, plus the handshakes. Reuse connections.
- **Small responses fit in the first round trip** if they are under 14 KB.
- **Distance is the enemy**: a CDN shortens the RTT, and with it the handshake, slow start and recovery.
- **Many small writes** can meet *Nagle's algorithm* (hold small segments until an ACK comes) and *delayed ACK* (hold the ACK for up
  to 40 ms), each waiting for the other. Write whole messages, or set `TCP_NODELAY`, as most HTTP libraries do.
- Several **parallel connections** fill a long link faster, which is why download tools use them.

## Summary

- Duplicate ACKs are a cheap loss; a timeout is an expensive one.
- In flight = the smaller of the receive window (the receiver's memory) and the congestion window (the network).
- Slow start doubles from 10 segments; after that, growth is slow and losses cut the window.
- Throughput is at most window / RTT; filling a link takes a window of bandwidth x RTT.

## Further reading

- RFC 5681, "TCP Congestion Control", and RFC 6298, "Computing TCP's Retransmission Timer": <https://www.rfc-editor.org/rfc/rfc5681>
- RFC 9438, "CUBIC for Fast and Long-Distance Networks": <https://www.rfc-editor.org/rfc/rfc9438>
- Cardwell and others, "BBR: Congestion-Based Congestion Control", ACM Queue: <https://queue.acm.org/detail.cfm?id=3022184>
- Ilya Grigorik, *High Performance Browser Networking*, "Building Blocks of TCP": <https://hpbn.co/building-blocks-of-tcp/>
- Peterson and Davie, *TCP Congestion Control: A Systems Approach*: <https://tcpcc.systemsapproach.org/>
