Write `EventStore` and `OrderRepository`.

**`EventStore`**: one stream of events per order, in one global log.

| Member | Does |
| --- | --- |
| `version(streamId)` | events in the stream; 0 if none |
| `append(streamId, expectedVersion, events)` | if the stream is not at `expectedVersion`, throw `EventStore.ConcurrencyException` (a `RuntimeException` you declare) with `"<id> is at version <v>, not <expected>"`; an event for another order is an `IllegalArgumentException`; either way nothing is written. Otherwise add them and return the new version |
| `load(streamId)` | the stream's events in order |
| `readAll(afterPosition)` | the `StoredEvent(streamId, version, position, event)` after that position; positions count the global log from 1 |

**`OrderRepository(store)`**: `load(id)` rebuilds the order (`null` if the stream is empty);
`save(order)` appends its pending events, expecting the version the order had before them
(`order.version()` minus their count); with nothing pending it does nothing.

> [!NOTE]
> Optimistic concurrency is what makes two clerks editing one order safe without locks: the
> second save fails, and the caller reloads and decides again.
