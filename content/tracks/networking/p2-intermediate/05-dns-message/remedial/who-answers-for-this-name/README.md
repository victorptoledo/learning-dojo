# Who Answers for This Name?

Practice for *DNS Message*. You wrote the program that asks. Now write the server that **knows**: it has the records of one zone and gives the answers. Write `zone.py`. A `Record` has a `name`, a `type` and a `value`. All names are complete, without a final dot.

**`Zone(origin, records)`** checks the records and raises a `ValueError` for:

- a name that is not the `origin` or below it (`notexample.com` is not below `example.com`);
- a `CNAME` on a name that has any other record, or two of them. So the origin can never have one, because there is always an `NS`.

**`answer(name, type) -> Answer`** returns `Answer(status, records)`. Names and types are compared without case. Go through these steps:

1. The name is not in this zone: `REFUSED`.
2. **Delegation**: on the way from the origin down to the name (the name itself included, the origin not) there is a name with `NS` records. Then this part of the zone belongs to somebody else: `REFERRAL` with these `NS` records, for every type. The first one from the top counts.
3. The name exists: `NOERROR` with the records of this type, in the order of the zone. With a `CNAME`, and when somebody asked for another type, the answer has the `CNAME` and then the answer for its target, and so on. When the target is outside of the zone, does not exist, or is delegated, stop there: the client goes on alone. In a circle, stop before the first record that is there already.
4. The name exists, but not this type: `NOERROR` without records. This is so for `b.example.com` too, when only `a.b.example.com` has records: a name in the middle exists.
5. **Wildcard**: the name does not exist. Go up to the nearest name above it that does exist. When there is a `*` directly below **that** one, answer with its records as in 3 and 4, but with the name that was asked for. A name such as `x.y.example.com` can also come from `*.example.com`.
6. Otherwise `NXDOMAIN`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
