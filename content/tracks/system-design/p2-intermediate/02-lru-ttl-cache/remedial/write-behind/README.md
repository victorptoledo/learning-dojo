# Write Behind

Practice for *LRU + TTL Cache*. There the cache was about reading. This one is about **writing**. A game saves the position of each player ten times per second. The database does not need every step: the cache takes the value at once and writes the **last** one after a short time. Write `WriteBehind(Store store, int batch)`.

| Method | What it does |
| --- | --- |
| `void put(String key, String value)` | keeps the value and marks the key as **dirty**. When `batch` different keys are dirty, it calls `flush()` |
| `Optional<String> get(String key)` | the newest value, from the cache or from the store. What it reads from the store, it keeps. A key that the store does not know is not kept |
| `int flush()` | writes all dirty keys with **one** `store.saveAll(...)`, in the order in which they **became** dirty, and returns how many. Nothing dirty: no call |
| `int dirty()` | how many keys wait |

- A second `put` of a dirty key changes the value but not its place in the order.
- When `saveAll` throws, all keys stay dirty with their newest values, and the exception goes on. After the next success nothing is lost.
- A `put` with the value that the cache already has for a **clean** key is no change: nothing gets dirty.

The price: between `put` and `flush` a crash loses data. For positions in a game that is fine. For money it is not. Here it is for one thread only.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
