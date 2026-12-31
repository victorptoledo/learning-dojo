# Follow the Links

Practice for *Cursor Feed*. You made cursors. Now you use somebody else's pages. A good client never builds the next address by itself: the server gives it in the `Link` header (RFC 8288). Write `LinkHeader` and `Pages`.

```text
Link: <https://api.example/songs?cursor=a%2Cb>; rel="next", </songs>; rel="first"; title="Start, here"
```

**`LinkHeader.parse(String header)`** returns a map from each relation to its address:

- links are separated by commas, but a comma can also be inside `<…>` or inside quotes, so `split(",")` is not enough;
- after the address come parameters: `; name=value` or `; name="value"`, with any spaces around `;`. Only `rel` matters, and names have no case;
- one `rel` can have several relations with spaces: `rel="first prev"`. Relations have no case either: return them in small letters. The first link of a relation wins;
- `null`, or a link without `rel`: nothing for it. You can expect that the header has no other mistakes.

**`Pages.all(String start, Function<String, Page> get, int most)`** collects the items of all pages. A `Page` has `items` and `link` (the header, or `null`).

- It follows `next` until a page has none. An empty page is **not** the end: a filter can make a page empty, and there can be more behind it.
- An address can be relative: resolve it against the address of the page that had it.
- An address that was already visited would be an endless loop: `IllegalStateException` with `loop at ` and the address.
- After `most` pages it stops with `IllegalStateException("more than " + most + " pages")` when there would be another one.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
