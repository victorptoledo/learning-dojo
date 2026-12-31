# The Safe Highlight

Practice for *Safe Comments*. A help page marks the words of a search and gets messages from a chat window in an `<iframe>`. Three small
functions in **`app.js`** decide what the page trusts. `index.html` is done.

| Code | What it does |
| --- | --- |
| `highlight(text, query)` | returns a `DocumentFragment` with the whole text, where every match of `query` is inside a `<mark>` |
| `returnPath(value)` | returns where to go after the login |
| `readMessage(event, trustedOrigin)` | returns the text of a chat message, or `null` |

- **highlight**: ignore upper and lower case, but keep the letters of the text as they are. The query is plain text: `c++` or `.` have no special meaning.
  A blank query marks nothing. Build the parts with `append` and `textContent`: both the text and the query come from strangers.
- **returnPath**: `?next=/orders?page=2` is fine, `?next=https://evil.example` is an **open redirect**. Parse with
  `new URL(value, location.origin)` and return `pathname + search + hash` only when the origin is still `location.origin`. In all other cases, `null`
  included, return `"/"`. Checking for a first `/` is not enough: `//evil.example` starts with one.
- **readMessage**: any page can send a `message` event to yours. Return `event.data.text` only when `event.origin` is **exactly** `trustedOrigin` and
  `event.data.text` is a string.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
