Write `Receiver(int rememberIds)` and `receive(delivery)`, which returns an `Outcome`.

Webhooks arrive **at least once** (the sender retries when it did not hear your `200`) and in
**any order** (retries overtake each other). Each `Delivery` names a resource and that
resource's version.

1. An event id seen before is a `DUPLICATE`.
2. Otherwise remember the id: keep only the last `rememberIds` ids (drop the oldest); fewer
   than 1 is an `IllegalArgumentException`.
3. A version not above the last one applied for that resource is `STALE`.
4. Otherwise it is `APPLIED`: record the version and keep the body as the resource's state.

`state()` returns resource → body of the applied version.

> [!NOTE]
> The id check is cheap but bounded: an id forgotten long ago can come back. The version
> check is what keeps the state right whatever happens, which is why APIs put a version or an
> `updated_at` in every event.
