# Reader Settings

Practice for *Checkpoint 2*. The settings page of a news reader. `index.html` is done. Write **`app.js`**.

The form `#settings` has three controls that belong to the **account**: `name`, `digest` (a select) and `sounds` (a checkbox). The checkbox `#dark`
is outside the form and belongs to **this device**.

| Code | What it does |
| --- | --- |
| `readForm(form)` | `{ name, digest, sounds }`: the name trimmed, and `sounds` as `true` or `false`. A checkbox that is off is missing from `FormData` |
| `changes(before, after)` | an object with only the keys of `after` whose value is different: `{ digest: "weekly" }` |

**The account.** On load, `GET /api/settings` gives the three values: put them in the form. **Save** (`#save`) is disabled while the form is the
same as the last saved values; every `input` event checks again. On submit, send only the changes: `PATCH /api/settings` with a JSON
body. Then `#status` says `Saved.`, the values just sent are the new saved ones, and the button is disabled again. If the response is not
`ok`, `#status` says `Not saved. Try again.`, the form keeps what was typed and the button stays enabled.

**The device.** `#dark` sets `data-theme="dark"` or `"light"` on `<html>` and stores the word in `localStorage` under `"theme"`. On load, use
the stored word; without one, follow `matchMedia("(prefers-color-scheme: dark)")`. Nothing about the theme goes to the server.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
