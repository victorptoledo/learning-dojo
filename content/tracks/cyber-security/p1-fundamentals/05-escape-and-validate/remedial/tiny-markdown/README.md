# Tiny Markdown

Practice for *Escape and Validate*. People want a little format in their comments. Sending their HTML to the page is the door for XSS, and removing "bad" tags with a search has failed for thirty years. The safe way goes in the other direction: **escape everything first**, then add only tags that *you* write. Create `tiny.py` with
`render(text)`.

| In the text | In the page |
| --- | --- |
| `**bold**` | `<strong>bold</strong>` |
| `` `code` `` | `<code>code</code>`; inside of it nothing else has a meaning |
| `[text](https://example.com)` | `<a href="https://example.com" rel="nofollow noopener">text</a>` |
| an empty line | a new paragraph: each one is in `<p>…</p>` |
| one line break | `<br>` |

- `& < > " '` become `&amp; &lt; &gt; &quot; &#x27;`, everywhere, also in the address of a link.
- An address has to begin with `http://` or `https://` (in any case). It has no spaces, quotes, `<`, `>` or `)`. Otherwise the text stays as it is, escaped: `[x](javascript:alert(1))` is just some letters on the page.
- Bold text can be inside of the text of a link. A link has no line breaks. `**` without a partner in the same paragraph stays `**`. An empty `****` is no bold.
- Spaces and line breaks at the beginning and the end of the text disappear. Several empty lines count as one. Without any text: `""`.

The tests put many attacks into your function and read the result with a real HTML parser. Only the tags of the table may be there.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
