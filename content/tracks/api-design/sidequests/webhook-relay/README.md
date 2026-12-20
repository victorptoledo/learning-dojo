# Sidequest: Webhook relay

Not every API answer fits in a request. Payment providers, Git hosts and shops tell you about
events by **calling you** (webhooks), and long work is accepted now and finished later. Both
directions have the same traps: forged or replayed calls, retries that repeat work, events that
arrive twice or out of order. You build both sides in package `dojo.webhooks`, in four stages:

1. **Signature:** sign each body with HMAC over a timestamp; verify with a freshness window and
   more than one secret, for rotations.
2. **Delivery:** a dispatcher that retries on a schedule, dead-letters what will never succeed,
   and switches off endpoints that are gone or keep failing.
3. **Jobs:** the asynchronous request-reply pattern: `202 Accepted`, a status resource, and a
   `303 See Other` to the result.
4. **Receiver:** deliveries are at least once and in any order; apply each change once and
   never go back to an older version.

`Endpoint`, `Event`, `Sender`, `Attempt`, `Response` and `Delivery` are given in the starter.
How it is checked: JUnit tests call what each stage README names, with fake senders and clocks
passed in as numbers of seconds. Build locally with `mvn test`.

When you are done, `[A]` copies a review prompt: ask an AI what a receiver should do with a
webhook while its own database is down, and how "thin" events (an id to fetch) change your
receiver.
