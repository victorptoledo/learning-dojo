# Sidequest: DHCP server for the office

You plug in a laptop and it has an address, a gateway and a DNS server. Behind that moment is one of the oldest
protocols still used every day: DHCP (RFC 2131). In this sidequest you write its server, in `dhcp.py`, in three stages:

1. **Pool:** which address each machine gets, for how long, and who never loses theirs.
2. **Messages:** the bytes on the wire, with the options that made the protocol last 30 years.
3. **Conversation:** discover, offer, request, acknowledge, renewals, refusals, and clients behind a relay.

How it is checked: pytest calls the names in each stage README. No socket is opened, and time is a number that the tests
control, so you need no privileges. `ruff` checks the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: ask what a machine that sends thousands of requests with invented MAC addresses would do to your
server, and which defences belong in the switch (*DHCP snooping*) and not in the server.
