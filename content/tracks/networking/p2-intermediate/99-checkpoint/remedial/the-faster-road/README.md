# The Faster Road

Practice for *A Caching Resolver*. A name often has several addresses: IPv6 and IPv4. When the first one is broken, the old way was to wait for the timeout, half a minute, and then to try the next. Browsers do it better: they begin the second attempt after a **short** time, while the first one is still running, and take whichever is ready first. This is called *Happy
Eyeballs* (RFC 8305). Write `race.py` with `asyncio`.

**`order(addresses) -> list[str]`**: IPv6 and IPv4 take turns, beginning with the kind of the **first** address. Inside of a kind, the order stays. When one kind is over, the rest follows. An address with a `:` is IPv6. An address that is there twice counts only once.

**`async connect(addresses, open, delay=0.25, limit=10.0) -> Won`** tries them in this order. `open(address)` is an async function: it returns a connection, or raises an `OSError`. `Won` has `address`, `connection` and `failed`: a dictionary from the address to the text of its error, for those that failed before.

- The next attempt begins `delay` seconds after the last one has begun, or **at once** when that last one fails before. (When an older attempt fails, it changes nothing: only the last one counts.)
- The first connection wins. **Cancel** all other attempts, and wait until they have ended. When another one has a connection in the same moment, close it with `connection.close()`: otherwise it stays open forever.
- All have failed: raise `AllFailed`, with `failed` in the order of the attempts. The same without any address.
- Nothing after `limit` seconds in total: cancel everything, and raise a `TimeoutError`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
