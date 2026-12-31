# Single Flight

Practice for *Idempotent Payments*. The front page needs a report that takes two seconds. The cache is empty, and a hundred requests come in at the same moment. All of them see "not there" and start the same query. The database dies. With **single flight** the first one does the work, and the others wait for **its** result. Write
`SingleFlight<K, V>`.

- `V run(K key, Supplier<V> work)`: when nobody is working on this key, the caller runs `work` itself, in its own thread. When somebody is, it waits and returns the same result, without running its own `work`.
- Different keys never wait for each other.
- An exception (any `RuntimeException` or `Error`) goes to **everybody** who was waiting, as the same object, not wrapped.
- When the work is over, the key is free. The next call works again: this is no cache.
- `null` is a result like any other.
- `int joined()` returns how many calls got a result, or an exception, without working.
- `work` can call `run` again with **another** key. With the same key it would wait for itself forever: throw an `IllegalStateException` with `key KEY is waiting for itself` instead, when the call comes from the thread that is working on this key.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
