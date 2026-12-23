# Stateful Firewall

A packet filter that looks at one packet at a time must open every high port to let replies in.
A **stateful** firewall remembers the conversations instead: the rules only decide who may
*start* one. Write the connection tracker behind that idea in `conntrack.py`, a small version of
what Linux netfilter, cloud security groups and every home router do.

`Packet` is given: `proto` is `tcp`, `udp` or `icmp`; `flags` are the TCP letters that matter here,
`S` (SYN), `A` (ACK), `F` (FIN), `R` (RST), such as `"SA"`. An ICMP **error** carries the packet that caused it
in `about`; other ICMP packets have `about=None`.

## 1. `Firewall(allow_new, max_entries=1000)`

`allow_new(packet) -> bool` is the policy: may this packet start a conversation?

`handle(packet, now) -> Verdict` classifies the packet and decides. `Verdict(action, state)`:

| `state` | When | `action` |
| --- | --- | --- |
| `established` | it belongs to a tracked conversation, in either direction | `accept` |
| `related` | an ICMP error about a tracked conversation, whoever sends it | `accept` |
| `new` | it could start a conversation | `accept` if `allow_new` says so, else `drop` |
| `invalid` | none of these | `drop` |

- A conversation is identified by protocol, both addresses and both ports. A reply has them
  swapped.
- For TCP, only a pure SYN (`flags == "S"`) can be `new`; any other untracked TCP packet is
  `invalid`. An untracked UDP packet is `new`. Untracked ICMP with `about=None` is `new`, tracked
  by its two addresses (the ports are 0). An ICMP error about an unknown conversation is
  `invalid`.
- Only an **accepted** new packet creates an entry. When the table already holds `max_entries`
  live entries, a new conversation is dropped (`Verdict("drop", "new")`), and the ones in
  progress go on working.

## 2. How long to remember

Each accepted packet of a conversation restarts its timer, whose length depends on its phase:

| Phase | Seconds |
| --- | --- |
| TCP, SYN seen, no reply yet | 120 |
| TCP, a reply has been seen | 7200 |
| TCP, a FIN seen in **both** directions | 120 |
| UDP, packets in one direction only | 30 |
| UDP, a reply has been seen | 120 |
| ICMP | 30 |

At `now >= last packet + timeout` the entry is gone. A TCP **RST** is accepted and removes the
entry at once. An ICMP error does not restart the timer of the conversation it is about.

A pure SYN from the original sender on an entry whose FINs were both seen starts a **new**
conversation: classify it as `new` and ask the policy again.

## 3. `entries(now) -> int`

The number of live conversations. Expired ones do not count.

There are 3 tests in `tests/test_visible.py` and more hidden ones.
