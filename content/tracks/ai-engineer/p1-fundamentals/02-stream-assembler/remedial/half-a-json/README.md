# Half a JSON

Practice for *Stream Assembler*. The model writes a recipe as JSON. After two seconds you have this:

```text
{"title": "Tomato soup", "steps": ["Cut the onions", "Fry th
```

`json.loads` refuses it. But the user would like to see the title now. Write `partial.py` with `read(text)`: it returns the value as far as it is known.

- Open lists, objects and **texts** are closed: here `{"title": "Tomato soup", "steps": ["Cut the onions", "Fry th"]}`.
- What nobody can know yet is left out: a key without a complete value (`{"a": 1, "b":` or `{"a": 1, "b`) and half a word such as `tr`.
- A **number** at the very end is left out too: `12` can still become `125`. With something behind it, such as `12,` or `12 `, it is complete.
- Half an escape at the end of a text is left out: `"a\` is `a`, and `"a\u00e` is `a`. An emoji can be two escapes in a row: `"a\ud83d` without the second half is `a`.
- Nothing known at all (an empty text, `tr`, `-`): return `None`.

A complete text gives the same as `json.loads`. A text that can never become JSON (`{"a" 1`, `[1,,`, `}`) raises a `ValueError`. (`json.JSONDecodeError` is one.)

A way that works: go through the text once and remember the open brackets and the last place where everything was complete. Then cut there, close the brackets, and let `json.loads` do the rest.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
