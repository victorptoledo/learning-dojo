# The Message Log

Practice for *Checkpoint 3*. A log like Kafka is simple: messages are added at the end, and each **group** of readers remembers how far it has read. Write a small one, and then a reader that can be trusted.

**`MessageLog`** has several partitions. An `offset` is a place in one partition and starts at 0.

| Method | What it does |
| --- | --- |
| `MessageLog(int partitions)` | |
| `Message append(String key, String body)` | goes to the partition `Math.floorMod(key.hashCode(), partitions)`: messages with the same key keep their order |
| `List<Message> poll(String group, int partition, int most)` | the next messages from the committed offset of the group on, at most `most`. It changes nothing: calling it again gives the same messages |
| `void commit(String group, int partition, long offset)` | the group has finished everything **before** this offset. Going back is allowed (to read again). Below 0 or behind the end: `IllegalArgumentException` |
| `long lag(String group)` | how many messages the group has not finished, over all partitions |

**`Balances(MessageLog log, String group)`** is a reader. The key of a message is an account, the body an amount such as `-30`.

- `int run(int partition)` polls up to 10 messages, books each amount and commits. It returns how many it booked. The order is: **first book, then commit**. If it stops between the two, the messages come again: *at least once*.
- So a message can come twice, and an amount must be booked **once**. `Balances` remembers, for each partition, the last offset that it has booked, and skips what it already knows.
- A body that is not a number must not stop the partition forever: it goes to `broken()` (once), and the reader goes on. `run` does not count it.
- `long of(String account)` is the balance.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
