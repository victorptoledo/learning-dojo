# Message Search

Practice for *Index Tuning*. `fixture/01_messages.sql` creates 100 000 rows of
`messages (id, chat_id, sent_at, flagged boolean, body)`, always the same ones. About 1 message in 500 is
flagged. Besides the primary key there is one index, `messages_sent_at`.

## `indexes.sql`

The app runs these two queries all day:

```sql
-- the latest messages of a chat
SELECT id, sent_at FROM messages WHERE chat_id = 7 ORDER BY sent_at DESC LIMIT 20;

-- the oldest flagged messages, for a moderator
SELECT id, sent_at FROM messages WHERE flagged ORDER BY sent_at LIMIT 20;
```

Write **two** `CREATE INDEX` statements, so that after `ANALYZE` neither plan has a `Seq Scan`, a `Sort` or a
`Filter`. The index for the moderator must be **small**: it holds only the flagged messages.

## `one_day.sql`

```sql
SELECT count(*) FROM messages WHERE sent_at::date = DATE '2026-03-10';
```

The cast hides the column from its index. Write the same count as a **range** on `sent_at`, so that the plan
can use `messages_sent_at`. Times are in UTC.

> [!TIP]
> In a composite index, the column compared with `=` comes first and the column of `ORDER BY` after it.
> `CREATE INDEX ... WHERE condition` makes a partial index. A day is `>=` its midnight and `<` the next one.

Try it in `play`: `EXPLAIN SELECT ...`, then `\i indexes.sql`, `ANALYZE;` and `EXPLAIN` again.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
