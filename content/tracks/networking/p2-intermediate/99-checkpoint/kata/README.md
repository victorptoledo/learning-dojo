# Integration Kata: A Caching Resolver

Every name your programs look up goes through a recursive resolver. Build one in `resolver.py`:
it starts at the root, follows referrals, caches what it learns and survives servers that do not
answer or lie. There is no real network: `query` is a function you are given.

```python
Resolver(query, roots, clock).resolve("www.example.com", "A")  # -> Answer("NOERROR", [Record(...)])
```

- `query(server_ip, name, rtype) -> Reply` asks one server. It raises `TimeoutError` when the
  server does not answer.
- `roots` is a list of root server addresses. `clock()` returns the time in seconds.
- `Record(name, type, ttl, value)`, `Reply` and `Answer` are given. Names are lower case, without
  a final dot; `resolve` accepts any case and a final dot.

## 1. Referrals

Ask the servers you have, starting at the roots. A `Reply` is one of:

- **answers**: `answers` is not empty (go to 3 if it is a `CNAME`);
- **a referral**: no answers, and `authority` has `NS` records for a zone closer to the name. Ask
  those servers next. Their addresses may come as **glue**, `A` records in `additional`;
- **the name does not exist**: `rcode` is `NXDOMAIN`; or it exists **without that type**: rcode
  `NOERROR`, no answers, no `NS` records. Both are final answers, with no records.

If a name server has no glue, resolve its own `A` record first.

## 2. Servers that fail or lie

- On a `TimeoutError`, or a reply with rcode `SERVFAIL` or `REFUSED`, try the next server of the
  same zone, in order. When all have failed, the answer is `Answer("SERVFAIL", [])`.
- **Bailiwick:** accept glue only for the names listed in the `NS` records **and** only when that
  name is inside the zone the answering server is responsible for (a `com` server may give the
  address of `ns1.example.com`, not of `ns1.bank.org`; the root may give any). Other glue is
  ignored: that is how caches were poisoned.
- A referral must make progress: the new zone must be an ancestor of the name (or the name
  itself) and **longer** than the zone of the server that answered. Otherwise treat it as
  `SERVFAIL` from that server.
- One `resolve` call may send at most **50** queries; after that the answer is `SERVFAIL`. This
  stops long chases. Name servers that **need each other** (each one's address is only known to
  the other) may loop without sending a query once their referrals are cached, so do not look up
  a name server that you are already looking up.

## 3. Aliases

If the answer is a `CNAME` and you asked for another type, put it in the result and continue with
its target, reusing records of the same reply when it already has them. After 8 aliases, answer
`SERVFAIL` with no records. The `rcode` is that of the last name.

## 4. The cache

- Keep the records of each name for the smallest `ttl` among them, and return cached
  records with the **remaining** TTL. At the moment the TTL reaches 0 the entry is gone.
- Keep `NXDOMAIN` and "no such type" for `reply.negative_ttl` seconds.
- Keep referrals too: a second name in `example.com` must not ask the root again. Start at the
  closest zone whose servers you still know.
- Never cache `SERVFAIL`.

There are 3 tests in `tests/test_visible.py` and more hidden ones. `tests/internet.py` is the toy
internet they use.
