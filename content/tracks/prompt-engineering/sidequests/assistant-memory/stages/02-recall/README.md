Put only the notes that matter into the prompt, in a token budget.

- `estimate_tokens(text)` is `ceil(len(text) / 4)`. `words(text)` is the set of lower-case
  `[a-z0-9]+` words of a text without these `STOPWORDS`: `a an and are as at be but by do does
  for from has have how i in is it its me my of on or our so that the their them they this to
  was we what when where which who why will with you your`.
- `note_line(note)` is
  `<note key="customer.plan" kind="fact" date="2026-05-30">text</note>`, with the text escaped
  by `html.escape(text, quote=False)`. `render_notes(notes)` wraps the lines, one per line, in
  `<memory>` and `</memory>`; no notes give `""`.
- `score(note, query, now, half_life=30 days)` is
  `overlap × importance × 0.5 ** (age / half_life)`, where `overlap` counts the query's words
  found in the note's text and its key (with `.` and `-` read as spaces), plus one for a
  `preference`, which always matters a little.
- `ranked(memory, query, now)` gives the active notes with a score above zero, best first, ties
  by key. `recall(memory, query, now, budget)` takes them in that order while the tokens of
  their lines fit the budget, and **stops at the first one that does not fit**: skipping it for
  a smaller one further down would put a less relevant note in its place.
