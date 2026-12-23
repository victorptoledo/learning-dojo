# Sidequest: Authoritative DNS server

When a resolver has followed all the referrals, it reaches a server that answers "yes, this is mine, and this is the address". That is
an **authoritative** server, like NSD, Knot or the ones behind Route 53. In this sidequest you write one, in `dnsd.py`, and at the end you can ask it questions with `dig`. Four stages:

1. **Zone file:** read the text format that DNS administrators have written since 1987.
2. **Lookup:** aliases, wildcards, delegations, and the difference between "no such name" and "no such record".
3. **Wire:** answer the bytes of a query with the bytes of a response, compressed and within the size that fits.
4. **Service:** UDP and TCP sockets, many clients, bad messages, and a command line.

How it is checked: pytest calls the names in each stage README, and in the last stage talks to your server on the loopback interface. `ruff` checks
the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: ask how your server could be used in an *amplification attack* against someone else, and what
real servers do about it.
