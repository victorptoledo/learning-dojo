# Chat Filter

Practice for *Text Toolkit*. Write three functions in `chat.py` with `re` and `unicodedata`.

**`plain(name)`** is a key for finding people: no accents, no case, no compatibility forms, no
spaces around. `"  JOSÉ "`, `"Jose"` and `"ｊｏｓｅ"` (full-width) all give `"jose"`, and `"Weiß"`
gives `"weiss"`. Decompose with NFKD, drop the combining marks, then casefold.

**`mask(text, words)`** replaces every whole word found in `words` with as many `*` as it has
characters:

```python
mask("Darn, that darned C++ again", ["darn", "c++"])   # "****, that darned *** again"
```

- Case is ignored, and the words are literal text: `"a.b"` does not match `"axb"`.
- A match has no letter, digit or `_` right before or after it. `\b` does not work next to `+`:
  use `(?<!\w)` and `(?!\w)`.
- When two words could match at the same place, the longest wins.
- Empty words are ignored; no words leaves the text unchanged.

**`parse_size(text) -> int`** reads a size in bytes: `"512 B"`, `"10KB"`, `" 3 mb "`. The units
are `B`, `KB` (1024) and `MB` (1024 × 1024), in any case, with optional spaces around and
between. The number is whole and uses ASCII digits. Anything else raises `ValueError`: `"10"`,
`"KB"`, `"1.5 MB"`, `"-1 KB"`, `"10 KB extra"`, `"٣ KB"`.

Tools: `unicodedata.normalize`, `unicodedata.combining`, `str.casefold`, `re.escape`, `re.sub`
with a function, `re.fullmatch`, `re.ASCII`, `re.IGNORECASE`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
