An agent does not need the whole repository in its prompt. Give it references and tools to open
what it needs, the way you search and open a few files to fix a bug. `Tool`, `validate`,
`tool_definitions`, `call_tool` and `estimate_tokens` are given.

**`workspace_tools(files, max_tokens=200)`** takes `{path: text}` and returns three `Tool`s:

| Tool | Parameters | Answers |
| --- | --- | --- |
| `list_files` | `prefix` (optional) | the paths under the prefix, sorted, one per line; `no files under 'lib/'` |
| `search` | `pattern` (a regular expression), `prefix` (optional) | every matching line as `path:line: text`, with the text stripped, by path then line; `no matches` |
| `read_lines` | `path`, `start` (from 1, default 1), `count` (1 to 200, default 40) | the lines of the window, numbered: `12| text` |

Give each tool a JSON schema with these properties, the right types and limits, `required` where
a parameter has no default, and `additionalProperties: false`. Then `call_tool` turns a bad call
into an error the model can fix: `invalid input: $.count: must be at most 200`.

**The budget.** No answer is longer than `max_tokens`. Count each line with its newline using
`estimate_tokens`, keep lines while they fit, and end with a marker for the rest:

- `... 2 more (narrow the prefix)` for files;
- `... 58 more matches (narrow the pattern or the prefix)` for matches;
- `... continue with start=22` for lines, giving the line to start from next.

**Mistakes** raise a `ValueError`, which `call_tool` returns as an error:

- an invalid pattern: `bad pattern: ` and the regular expression's own message;
- an unknown path: `no file 'src/nope.py'; use list_files`;
- a `start` past the end: `src/db.py has 4 lines`.

> [!NOTE]
> Every marker tells the model what to do next. A truncated result that only says "truncated"
> gets the same call again; one that says `start=22` gets the next page.
