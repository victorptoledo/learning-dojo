# Load More

Practice for *Live Search*. A blog shows its posts a page at a time. `index.html` is done. Write **`app.js`**.

The API is `GET /api/posts?page=1`. It answers `{ "posts": [{ "id": 1, "title": "..." }], "nextPage": 2 }`, and `nextPage` is `null` on the last
page.

| Code | What it does |
| --- | --- |
| `fetchPage(page)` | returns the parsed answer. When the response is not `ok`, throws an `Error` with the status in its message |
| `loadMore()` | loads the next page and adds one `<li>` per post to `#posts`, with the title as text |

On the page:

- load page 1 at once, and the next page on each click on **Load more**;
- while a page is loading, the button is `disabled` and `#status` says `Loading…`;
- after a page arrives, `#status` says how many posts are on the screen: `3 posts`, `1 post`;
- after the last page, the button is `hidden`;
- when a page fails, `#status` says `Could not load the posts.`, and the button is enabled with the text `Try again`. It asks for the
  **same** page. Its text goes back to `Load more` when that works.

The posts already on the screen always stay. `try`, `catch` and `finally` fit well here.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
