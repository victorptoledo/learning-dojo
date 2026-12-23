# Checkpoint 2: Transport and Names

This checkpoint closes the **Transport and Names** phase. It has two parts, and you need both:

1. **The quiz** (press **Q**): eight questions over the whole phase. You need 7 right.
2. **The integration kata** (press **Enter**): a recursive resolver that starts at the root,
   follows referrals and aliases, caches by TTL and does not believe everything it is told.

Do them in any order. Before you start, review:

| Lesson | Ask yourself |
| --- | --- |
| UDP and TCP | What identifies a connection? Which side ends in `TIME_WAIT`, and why? What does a RST mean? |
| Reliability and congestion | What limits a transfer: the receiver, the network or the link? Why is a timeout worse than three duplicate ACKs? |
| DNS | What is the difference between NXDOMAIN and an empty answer? What is glue? What does a TTL promise? |

> [!TIP]
> If a quiz question surprises you, open the lesson it comes from again before retrying. The
> explanation after each answer says which idea it tests.
