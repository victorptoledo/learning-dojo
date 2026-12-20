Readers can now mark a review as helpful. The vote must feel instant, must not be forgeable
from another site, and must survive the feed throwing its row away. Reviews arrive with a
`helpful` count (missing means 0).

**The button.** Each row gets `<button type="button" class="helpful" data-id="<id>"
aria-pressed="false">Helpful (12)</button>`, `aria-pressed="true"` once the reader voted. In
`style.css`, place it at the top right of the row, so the row stays 120 px:
`.review .helpful { position: absolute; top: 0.5rem; right: 1rem; }`. Listen for clicks once,
on the feed (rows come and go), not on every button.

**The vote is optimistic.** A click flips the vote and changes the count by one at once, then
sends `POST /api/reviews/helpful` with the JSON body `{"id": 1, "helpful": true}` (`false` to
take it back) and `Content-Type: application/json`:

- **Success:** the answer `{"id": 1, "helpful": 18}` gives the real count, which replaces
  yours.
- **`403`:** roll the vote back, and say `Your session has expired. Reload the page to vote.`
  in `#reviews-status`.
- **Any other failure** (another status, or no network): roll back and say `Your vote could
  not be saved. Try again.`
- **Clicks on the same review** while its vote is on its way are ignored.

**CSRF: the double-submit cookie.** The answer to `GET /api/reviews` sets a cookie `csrf`
(`SameSite=Strict`, readable by scripts). Send its value, decoded with `decodeURIComponent`,
in an `X-CSRF-Token` header. Read the cookie at each vote, not once: it can change. Another
site can make the browser send the cookie, but it cannot read it, so it cannot copy it into the
header.

**State lives in the data.** Keep `voted` and `helpful` on the review objects, not in the DOM.
A row scrolled out of view is thrown away, and the one built when it comes back must show the
same vote.

> [!NOTE]
> Optimistic updates trade a rare rollback for an interface that answers in the same frame:
> good for INP, as long as the rollback is visible and announced.
