# A Secret in Pieces

Practice for *Guardrail Filter*. That filter saw the whole answer. But answers come as a **stream**: `sk-li`, `ve-4`, `2abc`. When you check every piece alone, you find nothing. When you wait for the end, nobody needs the stream. Write `stream_filter.py`:

**`class StreamFilter(secrets, replacement="[hidden]")`** for a list of texts that must never reach the user.

- `feed(piece) -> str` returns what can be shown **now**. It holds back the end of the text only when this end can still become a secret, and never more than necessary: after `The key is sk-l` it returns `The key is ` and keeps `sk-l`.
- `close() -> str` returns what is left when the stream is over. After that, `feed` raises a `RuntimeError`.
- `found` counts the secrets.

The rules:

- Capital and small letters are the same: a model can be asked to write a secret in capitals. What is not a secret is shown as it was.
- At one place, the **longest** secret wins: with `abc` and `abcdef` as secrets, `abcdef` becomes one `[hidden]`. So after `abc` you must wait and see. In general, the secret that begins first wins.
- After a secret, go on behind it. The replacement itself is never searched.
- All pieces together must give the same result, no matter where the cuts are. An empty piece is fine.
- An empty secret, or an empty list: `ValueError`.

**`async def filtered(pieces, secrets)`** is a generator around it: it takes an async iterator of pieces and yields every part that is not empty.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
