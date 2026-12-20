Let a model write the notes: after a conversation, a **metaprompt** shows it the conversation and
the notes already kept, and asks for changes. Write that prompt as `EXTRACT_PROMPT`, a
`str.format` template with the placeholders `{notes}` and `{transcript}`. The wording is yours:
say what deserves a note (durable facts, preferences, open tasks), what does not (secrets,
one-off details, what is already kept), and show the exact reply format below. The tests only
check where your text and the two blocks end up.

- `render_extract_prompt(turns, existing, *, max_chars)` fills `{notes}` with
  `render_notes(existing)` (or `(none)`) and `{transcript}` with one
  `<turn role="user">text</turn>` per `(role, text)`, joined by newlines. Each text is **first**
  cut to `max_chars` characters plus ` [truncated]`, **then** escaped, so a cut never splits
  an entity such as `&amp;`.
- `parse_notes(reply)` reads `<note key="..." kind="..." importance="...">text</note>` (the
  attributes in any order) and `<forget key="..."/>`, in reply order, and returns
  `(proposals, problems)`. A `Proposal(key, text, kind, importance)` has `text=None` for a
  forget. The text is unescaped and stripped. An item with problems (from `check`, or a note
  without `</note>`) is left out and reported as `item N: ...`, counting every item from 1.
- Models copy what they read: **redact** e-mail addresses as `[email]` and phone numbers (a
  digit, 8 or more digits, spaces and `()+.-`, ending in a digit) as `[phone]` before a note is
  kept.
- `apply(memory, proposals, *, at, source)` applies them in order and returns one line each:
  `added k`, `updated k`, `unchanged k` (same text, kind and importance: no new version),
  `forgot k`, or `missing k` for a forget of a key that does not exist.
