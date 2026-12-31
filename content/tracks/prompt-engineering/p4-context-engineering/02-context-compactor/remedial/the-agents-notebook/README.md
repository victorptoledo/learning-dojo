# The Agent's Notebook

Practice for *Context Compactor*. Compacting throws things away. For a long task, a good agent has a **notebook** outside of its context: it writes down what it has decided, and after the cut it reads it again. For the model this is one more tool. Write the class `Notebook(limit=2000)` in `notebook.py`; `limit` is the largest number of
characters in all notes together.

**`run(command) -> str`** gets the arguments of the tool call as a dictionary, and returns the text that the model sees. It never raises an exception for a mistake of the model. Instead it returns a text that begins with `error: ` and says what to do.

| `action` | Other fields | What it does |
| --- | --- | --- |
| `list` | – | one line for each note: `plan (120 characters)`, sorted by name, or `the notebook is empty` |
| `read` | `name` | the text with line numbers: `1: Buy milk` |
| `write` | `name`, `text` | a new note, or the **complete** new text of an old one: `saved plan (8 characters)` |
| `replace` | `name`, `old`, `new` | changes one place. `old` must be there exactly **once** |
| `delete` | `name` | `deleted plan` |

The errors:

- `error: no note plan. There are: ideas, todo` (sorted; or `There are none.`), for `read`, `replace` and `delete`;
- `error: old is not in plan. Read it first.` and `error: old is 3 times in plan. Use a longer text.`;
- `error: 2150 of 2000 characters. Shorten or delete something first.`, and nothing has changed. The new text of a note replaces the old one, so count the size **after** the change;
- `error: a name has only a-z, 0-9 and -, and at most 40 characters` for `write`: the names could become files later, and `../../etc` is not a name;
- `error: write needs text` when a field is missing or is no text: the first one in the order of the table. This comes before everything else. An unknown action: `error: unknown action x. Use list, read, write, replace or delete.`

**`for_prompt() -> str`** is what your program puts into the context after a cut, without waiting for the model to ask:

```text
<notebook>
<note name="plan">
Buy milk
</note>
</notebook>
```

It is sorted by name, and an empty text without notes. In the texts, `&`, `<` and `>` are escaped: a note may quote a stranger.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
