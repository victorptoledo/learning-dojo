# Almost the Same Question

Practice for *Semantic FAQ Search*. Half of the questions in a help chat have been asked before, only with other words. A **semantic cache** compares the meaning and gives the old answer: no waiting, no costs. It is also a good way to give wrong answers fast, so be careful. Write `cache.py`:

```python
SemanticCache(embed, ask, threshold=0.9, seconds=3600, now=time.monotonic)
```

`embed(text)` returns a vector of length 1 (so the dot product is the similarity), and `ask(text)` asks the model.

**`answer(question, user=None) -> Answer`** returns `Answer(text, cached, similarity)`:

1. Look at the stored questions of the same `user`. `None` is the shared part, for answers that are good for everybody. **Never** give an answer of one user to another, or from a user to the shared part or the other way round.
2. Entries older than `seconds` do not count (exactly `seconds` is too old). Delete them.
3. The **most similar** entry wins (the newest, when two are the same). With a similarity of at least `threshold`, its text is the answer: `cached=True` and the similarity.
4. But when the **numbers** in both questions are different, it is no hit, however similar they are: "refund for order 17" and "refund for order 71" look the same to an embedding. Numbers are runs of digits, compared as sorted lists. Then the next similar entry can still win.
5. Otherwise ask the model, store the answer and return it with `cached=False` and `similarity=None`. When `ask` raises an exception, nothing is stored.

An answer from the cache does not live longer because of a hit. **`forget(user)`** deletes everything of this user, for example after the profile has changed. `hits` and `misses` count.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
