# The Prompt Linter

Practice for *Ticket Triage*. Code has linters. A prompt is code too, and the same small mistakes come back in every review. Write `lint(prompt) -> list[Finding]` in `lint.py`. A `Finding` has `line` (from 1), `rule` and `text`. Sort by line, then by rule. In one line, a rule reports only the **first** place that it finds.

| Rule | It finds | `text` |
| --- | --- | --- |
| `vague` | one of `VAGUE`, as a whole word | the word as it stands there |
| `only-no` | a line that begins with `do not`, `don't`, `never` or `avoid` and says nothing about what to do **instead**: it has no `instead`, `but`, `only` and no `;` or `:` | the first words: `Never` |
| `shouting` | two or more words **side by side**, each in capitals with at least 4 letters | these words: `VERY IMPORTANT` |
| `placeholder` | something that nobody has filled in: `TODO`, `XXX`, `{{name}}`, `<insert …>` or `[insert …]` (`insert` in any case) | exactly this part |
| `open-tag` | a tag such as `<document>` that is never closed after it, or `</document>` that was never opened | the tag |
| `contradiction` | both words of a pair in `OPPOSITES` in the whole prompt, as whole words | `short and detailed`: in the order of the pair, at the line where the **second** one of the two appears first |

- Lines inside of an `<example>` … `</example>` block, with their own two lines, are only checked for `open-tag`: examples can be about anything.
- A tag is `<name>` or `</name>`, where the name has small letters, digits, `_` or `-`. Nothing with spaces. The same tag can be there many times, and each `</a>` closes the last open `<a>`.
- At the beginning of a line, ignore spaces and `- `, `* ` or `1. `.
- `vague`, `only-no` and `contradiction` have no difference between capital and small letters.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
