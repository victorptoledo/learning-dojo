# Sidequest: Mini Spark

Spark's speed and its surprises come from a few ideas: nothing runs until an action asks for
it, data lives in partitions that are processed independently, and anything that needs all the
rows of a key **shuffles** them across the cluster. You build those ideas in `engine.py`, with
plain Python lists standing in for executors, in four stages:

1. **Lazy:** datasets are plans; actions run them partition by partition, and you count jobs
   and tasks; caching keeps what was computed.
2. **Shuffle:** rows move to the partition their key hashes to; `reduce_by_key` combines on the
   map side first, `group_by_key` does not, and you count the difference.
3. **Joins:** a small side is broadcast, a large one shuffled; a hot key is salted so one
   partition stops doing all the work.
4. **Sessions:** a secondary sort puts each user's clicks together and in order, and a pass over
   each partition cuts them into sessions.

How it is checked: pytest imports `engine` and calls what each stage README names; `ruff` checks
the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: show an AI your `join` and ask what Spark's
adaptive query execution does at that point that yours does not, and when broadcasting the
"small" side goes wrong.
