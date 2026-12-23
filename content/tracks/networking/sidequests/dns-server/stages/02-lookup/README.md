Write `lookup(zone, name, rtype) -> Result`, with this class:

```python
@dataclass
class Result:
    rcode: str
    authoritative: bool = True
    answers: list[Record] = field(default_factory=list)
    authority: list[Record] = field(default_factory=list)
    additional: list[Record] = field(default_factory=list)
```

The name can be in any case and may have a final dot. Take the first that applies:

1. **Not ours:** a name outside the zone is `REFUSED`, not authoritative and empty.
2. **Delegated:** if the name, or one above it, has `NS` records and is not the origin, that part belongs to other servers. Return a *referral*: `NOERROR`, **not** authoritative, no answers, those `NS` records in
   `authority`. With two such cuts, the one nearest the origin wins. It does not matter if you have records below the cut: they are only *glue*.
3. **The name exists:**
   - it has records of the type: they are the answers;
   - it has a `CNAME`: add it to the answers and continue from the start with its target, if it is in this zone. Stop when the target is outside, or was already visited. A question for `CNAME` gets it without following;
   - otherwise (*NODATA*): `NOERROR` with the zone's `SOA` in `authority`.
4. **It does not exist, but a wildcard covers it:** find the closest name above it that exists; if `*.` plus that name has records, continue as in 3, with the name of the question in the records.
5. **`NXDOMAIN`**, with the `SOA` in `authority`.

A name with no records but with others below it **exists**: with `a.b.example.com` in the zone, `b.example.com` is NODATA, and a `*.example.com` does not apply to `x.b.example.com`.

The `SOA` of a negative answer has as TTL the smaller of its own TTL and its last number: that is how long the resolvers will remember the "no".

After an alias, what comes later counts: the result has the `CNAME` records and the `rcode` and `authority` of the last name. If the target is delegated, the `authority` is the referral, and the
result is authoritative because of the alias.

`additional` saves a second question: the `A` and then `AAAA` records that this zone has (also glue) for the names in the `NS` and `MX` records of `answers` and then `authority`, without repeating any. Do not use wildcards for them.
