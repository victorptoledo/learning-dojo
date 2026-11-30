Write `edit.html` and `edit.js`: the owner's editor, on the same origin.

- On load, `GET /api/page` fills a form: a field labelled `Page title`, then one row per link
  with fields labelled `Title of link N` and `URL of link N` (N from 1), a button
  `Remove link N` and, from the second row, `Move link N up`. Under the rows, `Add link`
  (a new empty row) and `Save`.
- `Save` sends `PUT /api/page` with the whole page: `{ title, links }` in the order of the
  rows, each link with its `id` when it came from the API and without one when it is new.
  Edits typed in the fields must survive removing or moving a row.
- On `200`, the form shows the page the API answered (so new links now have their ids) and
  an element with `role="status"` says `Saved`.
- On `400`, for each error whose `pointer` is `/title`, `/links/N/title` or `/links/N/url`,
  mark that field with `aria-invalid="true"` and `aria-describedby` pointing at an element
  that shows the error's `detail`; move the focus to the field of the **first** error of the
  answer; and the status says the page was not saved. The next save clears the old marks.
- Valid HTML and no axe-core problems, with errors shown too.

> [!TIP]
> Give each field an id built from its row (`link-1-url`) and each message the field's id
> plus `-error`: a pointer then maps to an element with one regular expression.
