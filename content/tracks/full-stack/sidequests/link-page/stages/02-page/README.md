Write `index.html` and `page.js`: the public page, served from the same origin as the API.

- On load, `GET /api/page`. Show the title as the page's only `h1` and as the document
  title, and one `li` per link, in order, with an `a` whose text is the link's title and whose
  `href` is its URL.
- A page with no links shows `No links yet` in an element with `role="status"`.
- Titles are **text**: a title such as `<img src=x onerror=...>` must show those characters
  and create no element. Use `textContent`, never `innerHTML`.
- A URL that is not `http:` or `https:` (`javascript:alert(1)`) is shown as plain text, with
  no link: the API checks it, and the page does not trust that it did.
- A click on a link sends `POST /api/clicks` with `{ "id": ... }` as JSON, with
  `keepalive: true` so it survives the page being left, and then lets the browser follow the
  link.
- When the API answers an error or cannot be reached, an element with `role="alert"` says
  `Could not load the page`.
- Valid HTML and no axe-core problems: links stacked in a list need room to be tapped (at
  least 24px each, `display: inline-block` with some padding does it).

> [!TIP]
> `new URL(url).protocol` tells you the scheme; wrap it in `try` because a bad URL throws.
