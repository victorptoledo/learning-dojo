# The Long Letter

Practice for *The Thought Tree*. A report has 200 pages, and one prompt cannot hold it. The usual answer: summarize each part, then summarize the summaries. The pattern is called **map and reduce**. The hard questions are small: where do you cut, and what if the summaries are too long together? Write `letter.py`. A size is the number of **words** (`text.split()`).

**`parts(text, limit) -> list[str]`** cuts the text into parts of at most `limit` words:

- Paragraphs are separated by one or more empty lines. Put as many whole paragraphs as fit into one part, joined with one empty line. No part is empty.
- A paragraph that is larger than the limit alone: cut it into sentences. A sentence ends with `.`, `!` or `?` and a space or line break behind it. It begins a new part, and is filled with sentences in the same way, joined with one space. The rest of it is its own part: nothing follows behind it.
- A sentence that is still too large: cut it after each `limit` words.

**`summarize(text, model, limit) -> Result`** gives a `Result(text, calls, levels)`. `model(prompt)` returns a summary.

1. A text with at most `limit` words: one call with the text itself. That is level 1.
2. Otherwise one call for each part, in order. Join the answers with an empty line. This is the new text for the next level, and it begins at 1 again.
3. A model can answer with a text that is **not shorter**. When the new text does not have fewer words than the old one, raise `NotShorter`. Without this check you would pay forever.

An empty text (only spaces) is a `Result("", 0, 0)`, and a `limit` below 1 is a `ValueError` in both functions.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
