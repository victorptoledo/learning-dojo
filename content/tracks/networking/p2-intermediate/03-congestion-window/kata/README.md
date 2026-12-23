# Congestion Window

A TCP sender has two questions to answer with no help from the network: *how long do I wait
before I resend?* and *how much may I send at once?* Write both answers in `congestion.py`,
following RFC 6298 and RFC 5681. Times are in seconds, sizes in bytes.

## 1. `RttEstimator(min_rto=1.0, max_rto=60.0, granularity=0.001)`

`srtt` and `rttvar` start as `None`, `rto` starts at 1.0.

- `sample(rtt, retransmitted=False)`: the first sample R sets `srtt = R`, `rttvar = R / 2`.
  Later ones update **`rttvar` first**: `rttvar = 3/4·rttvar + 1/4·|srtt − R|`, then
  `srtt = 7/8·srtt + 1/8·R`. Then `rto = srtt + max(granularity, 4·rttvar)`, kept between
  `min_rto` and `max_rto`.
- A sample of a **retransmitted** segment changes nothing: you cannot know which copy was
  acknowledged (Karn's algorithm).
- `backoff()`, called at each timeout, doubles `rto` up to `max_rto`. The next valid sample
  computes `rto` afresh.

## 2. `CongestionWindow(mss=1460)`

`cwnd` starts at `10 * mss`, `ssthresh` at `math.inf`, `in_recovery` at `False`.

| Event | What it does |
| --- | --- |
| `on_ack(acked)` in **slow start** (`cwnd < ssthresh`) | `cwnd += min(acked, mss)` |
| `on_ack(acked)` in **congestion avoidance** | `cwnd += max(1, mss * mss // cwnd)`: about one segment per round trip |
| `on_ack(acked)` during recovery | recovery ends: `cwnd = ssthresh` and nothing else |
| `on_duplicate_ack(in_flight) -> bool`, the **third** in a row | **fast retransmit**: `ssthresh = max(in_flight // 2, 2 * mss)`, `cwnd = ssthresh + 3 * mss`, recovery starts; returns `True` (resend now) |
| `on_duplicate_ack` during recovery | `cwnd += mss` (one more segment left the network); returns `False` |
| any other duplicate ACK | counts it; returns `False` |
| `on_timeout(in_flight)` | `ssthresh = max(in_flight // 2, 2 * mss)`, `cwnd = mss`, recovery ends |

A new ACK or a timeout resets the count of duplicates.

## 3. Two numbers to reason with

- `rounds(size, mss=1460, initial=10) -> int`: how many round trips it takes to **send** `size`
  bytes on a new connection in slow start with no loss: `initial` segments in the first round,
  twice as many in each round after it. 0 bytes take 0 rounds.
- `throughput(window, rtt, bandwidth) -> float`: the bits per second one connection can reach:
  a full `window` (bytes) per round trip, but never more than the link's `bandwidth` (bit/s).

There are 3 tests in `tests/test_visible.py` and more hidden ones.
