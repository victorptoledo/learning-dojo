Add a search field before the status:

```html
<p class="search">
  <label for="search">Search reviews</label>
  <input id="search" type="search" autocomplete="off">
</p>
```

- **Debounce:** search runs **200 ms after the last keystroke**, not on each one. Typing
  `Reviewer 42` letter by letter changes the list once, and the input stays responsive (a
  good INP) however long the list.
- **Matching:** the trimmed query is found anywhere in the author or the review's text
  (`body`, or the **text** of the sanitized `bodyHtml`, never its markup), ignoring case and
  accents: `jose` finds `José`, `creme brulee` finds `Crème brûlée`.
- **Results:** the feed shows only the matches, as a feed of their own (`aria-setsize` is the
  number of matches, positions start at 1, the sizer fits them) scrolled to the top. The status
  says `111 of 5000 reviews match "Reviewer 42"`, `1 of 5000 reviews matches "kim"` or
  `No reviews match "xyz"`; an empty query brings back every review and the usual status.
- **Statistics:** an open panel shows the statistics of the matches.

> [!TIP]
> `text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase()` folds accents and case. Work
> out each review's searchable text once and keep it (a `WeakMap` keyed by the review), not
> on every keystroke.
