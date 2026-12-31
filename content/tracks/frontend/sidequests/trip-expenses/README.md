# Sidequest: Trip expenses

Ana, Bruno and Carla are back from Lisbon with a shoebox of receipts. You build the page that
splits them, in plain HTML and JavaScript, in four stages:

1. **Form:** an expense form with constraint validation and messages a screen reader
   announces, adding rows to a table with a running total.
2. **Balances:** delete buttons handled by one listener, each person's balance split to the
   cent, and the fewest transfers that settle everybody up.
3. **Undo:** a deletion that can be taken back for five seconds, announced in a live region,
   with the focus always somewhere sensible.
4. **Persistence:** expenses kept in `localStorage`, exchange rates fetched from an API, and
   the chosen currency kept in the URL.

How it is checked:

- `index.html`, `style.css` and `app.js` are yours. The tests open the page in headless
  Chromium (`dojo-web`), fill the form like a user, read the table and lists, run axe-core and
  html-validate, and answer `/api/rates` from a fake server.
- Keep the labels, ids and texts of the starter: the tests look for them.
- Try it with `docker run --rm -p 127.0.0.1:8080:8080 -v "${PWD}:/work" dojo-web serve`.

When you are done, `[A]` copies a review prompt: ask an AI how your page would behave with two
tabs open on the same trip.
