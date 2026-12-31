# Did It Really Say That?

Practice for *HR Policy Assistant*. Your assistant writes: `"Lunch is paid up to 20 euros" [meals]`. It looks trustworthy, and nobody checks it. But models invent quotes, or take the right one from the wrong page. A program can check this in a millisecond. Write `quotes.py`:

**`check(answer, sources) -> list[Quote]`**. `sources` is a dictionary from the id to the text. A quote in the answer is a text in `"…"` or `“…”` with a source in `[…]` directly behind it (spaces between are fine). Return them in their order as `Quote(text, source, verdict)`:

| Verdict | When |
| --- | --- |
| `ok` | the text is in this source |
| `wrong source` | it is not there, but in another one |
| `not found` | it is in no source |
| `unknown source` | there is no such id. This one comes first |
| `no source` | there is no `[…]` behind the quote. `source` is `None` |

What counts as the same text: no difference between capital and small letters, any spaces and line breaks are one space, `’` is `'`, and the spaces at both ends and one `.` or `,` at the end of the quote do not matter. A quote can leave something out with `...` or `…`: `"Lunch is paid ... in Germany"`. Then all parts must be there **in this order**, without overlapping. But it must be whole words: `"is paid"` is not in `his paid`.

Quotes with fewer than **three** words, like `"meal"`, are only names. Leave them out completely.

**`clean(answer, sources) -> str`** returns the answer with every quote that is not `ok` changed to `[quote removed]`, together with its source. Everything else stays exactly as it is.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
