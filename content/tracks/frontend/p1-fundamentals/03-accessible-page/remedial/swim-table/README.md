# The Swim Timetable

Practice for *Accessible Page*. A swimming pool shows its opening hours in a grid of `div`s. The page looks like a table, but a
screen reader reads "7 to 9, closed, 7 to 9" and nobody knows which day or which pool that is. Rewrite the grid in
**`index.html`** as a real table. `style.css` is done and styles both versions.

- One `<table>` with a `<caption>`: `Opening hours`.
- A `<thead>` with one row: `Day`, `Main pool` and `Small pool`, each a `<th scope="col">`.
- A `<tbody>` with one row per day. The day is a `<th scope="row">`, the hours are `<td>`s. The texts stay the same.
- The hours that are only a dash (`—`) mean *closed*. Replace each dash with the word `Closed`: a dash is read as nothing.
- The abbreviation in the notice needs its meaning: `<abbr title="lane swimming only">LSO</abbr>`.
- The notice has a sentence in Portuguese. Wrap that sentence, and only it, in `<span lang="pt">`, so that it is read with
  the right voice.

Remove the `div`s of the old grid. No ARIA is needed: `role="table"` on a `div` would only repeat what `<table>` already says.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
