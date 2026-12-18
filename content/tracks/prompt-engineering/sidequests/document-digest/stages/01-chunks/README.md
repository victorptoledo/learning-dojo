Split a document into chunks. Tokens are estimated as `ceil(len(text) / 4)` (`estimate_tokens`,
given).

| Name | Does |
| --- | --- |
| `paragraphs(text)` | `(start, end)` spans of the paragraphs: the text between blank lines (a line holding only spaces counts as blank), without leading or trailing whitespace; empty paragraphs are skipped |
| `pieces(text, max_tokens)` | the paragraph spans, except that a paragraph longer than `max_tokens × 4` characters is cut into pieces: at the last space within the limit (or exactly at the limit when there is none), with the whitespace after a cut skipped |
| `chunk(text, max_tokens=500, overlap=1)` | `{"index", "start", "end", "text"}` chunks, where `text` is `text[start:end]` |

**Chunking.** Go through the pieces, adding each to the current chunk while the chunk's text
(from its first piece's start to its last piece's end) stays within `max_tokens`. When the next
piece does not fit, close the chunk and start the next one with its last `overlap` pieces, then
drop pieces from the front of that overlap until the next piece fits. A `max_tokens` below 1 or
a negative `overlap` is a `ValueError`.

> [!TIP]
> The overlap is what lets "the deposit mentioned above" still find "above". Keeping the
> offsets lets every later step point back to the exact place in the document.
