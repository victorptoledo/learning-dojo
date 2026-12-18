An API program is run from its catalogue: every API with an owner, a contract and a maturity
label, and numbers that say whether consumers succeed. Write `Catalogue`, with static methods.

**`scorecard(apis, today)`** checks each `Api`, by name, against the style guide. The findings
of one API come in this order:

| Rule | Finding |
| --- | --- |
| an owning team | `stock: no owning team` (`owner` null or blank) |
| a contact | `stock: no contact` |
| a published contract, unless `EXPERIMENTAL` | `stock: BETA without a published contract` |
| experimental for at most `MAX_EXPERIMENTAL_DAYS` (90) days since `since` | `recommendations: experimental for 122 days (promote it or remove it)` |
| a `DEPRECATED` API has no consumers left | `legacy-cart: deprecated but still used by app, partner-b` (sorted, without repeats) |

**`timeToFirstCall(keys, calls)`** measures onboarding: for each consumer, the time from its
first `KeyIssued` to its first successful call (status 200 to 299) at or after that moment.

- Consumers without a key or without a success are left out: those are the ones to call.
- The result is sorted by consumer.

**`percentile(values, p)`** is the nearest-rank percentile: sort the values and take the one at
rank `ceil(p / 100 × n)`, counted from 1. Use integers (`(p × n + 99) / 100`), not floating
point. No values, or `p` outside 1 to 100, is an `IllegalArgumentException`.

> [!NOTE]
> "A new developer gets a first successful call in ten minutes" is a design review question.
> The median and the p90 of `timeToFirstCall` turn it into a number that you can watch improve.
