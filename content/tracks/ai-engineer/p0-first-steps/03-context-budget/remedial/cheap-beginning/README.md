# The Cheap Beginning

Practice for *Context Budget*. A chat sends its whole history with every request. Most of it is the same as last time, so many APIs have a **prompt cache**: the part at the *beginning* that is equal to an earlier request costs only a tenth. One changed word breaks it: everything after this word is new. Write `cache.py`.

A request is a list of blocks. A `Block` has a `text` and its number of `tokens`.

**`shared_tokens(before, now) -> int`**: the tokens of the blocks at the beginning that are the same in both. Compare whole blocks by their text, and stop at the first difference. A shared part with fewer than `MINIMUM = 1000` tokens is not kept by the API: return 0.

**`price(requests, per_million) -> float`**: what a list of requests costs, one after the other. For each request take the **best** shared part with any earlier request.

- New tokens cost `per_million`, shared ones a tenth of it.
- Writing into the cache is not free: the new tokens cost 1.25 times as much when the whole request has at least 1,000 tokens.
- `per_million` is the price of a million tokens.

**`best_order(blocks) -> list[Block]`**: each `Block` has a `changes` value too: how often it changes, from 0.0 (never) to 1.0 (with every request). Return a new list with the stable ones first. Blocks with the same value keep their order. This is the cheapest speed-up in this job: move the date from the top of the instructions to the end.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
