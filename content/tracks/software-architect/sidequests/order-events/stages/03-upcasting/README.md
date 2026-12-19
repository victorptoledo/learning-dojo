Events are stored for years, and the code that reads them keeps changing. In storage an event is a
`RawEvent(type, version, data)`: its type name, the schema version it was written with, and its
fields as text. Since the first release, two events changed:

| Event | v1 | v2 | v3 (current) |
| --- | --- | --- | --- |
| `OrderPlaced` | `customerName` | `customer` | |
| `LineAdded` | `qty`, `priceCents` (always euros) | `quantity`, `priceCents` | `quantity`, `cents`, `currency` |

Every other event is still at v1. Write `EventCodec` with static methods (the record `RawEvent` is
nested in it, with its data copied so it cannot change):

| Method | Does |
| --- | --- |
| `encode(event)` | the current version: `orderId` plus the event's fields; money as `cents` and `currency`, numbers as decimal text |
| `upcast(raw)` | applies one upcaster per version until the current one (`LineAdded` v1 goes to v2, then to v3, which adds `"currency": "EUR"`); a current event comes back as it is |
| `decode(raw)` | upcasts, then builds the `OrderEvent` |

Failures: an unknown type, or a missing field, is an `IllegalArgumentException`. A version above
the current one is an `IllegalStateException` with `"<Type> v<n> was written by a newer version"`:
this code must not guess what a newer release meant.

> [!NOTE]
> Upcasting keeps the old events as they were written and changes only how they are read. The
> alternatives are rewriting the store (risky, and it breaks every copy and audit) or keeping
> every old event class forever.
