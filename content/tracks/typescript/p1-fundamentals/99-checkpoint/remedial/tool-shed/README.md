# Tool Shed

Practice for *Checkpoint 1*. A shed keeps a list of tools, one per line: `id, name, copies`. Write
`shed.ts`. The types `Tool`, `Result` and `LineError` are given.

**`parseTool(line)`** returns a `Result<Tool>`: `{ ok: true, value }` or `{ ok: false, error }`.
Trim each field and check in this order:

| Problem | `error` |
| --- | --- |
| Not exactly 3 fields | `"expected 3 fields, got N"` |
| Blank id | `"empty id"` |
| Blank name | `"empty name"` |
| Copies that are not digits only (`"-1"`, `"1.5"`, `"two"`, `""`) | `"invalid copies: <text>"` |

**`Registry<T extends { id: string }>`** stores anything that has an `id`:

| Member | Does |
| --- | --- |
| `add(item)` | Stores it; throws an `Error` with the message `"duplicate id: <id>"` when the id is there |
| `get(id)` | The item, or `undefined` |
| `size` | A getter: how many items |
| `all()` | A new array with the items, in the order they were added |

Keep its storage private (`#items`).

**`loadShed(lines)`** returns `{ shed, errors }`. It adds each valid line to a `Registry<Tool>` and
skips blank lines. Every bad line, a repeated id included, gives a `LineError` with its **1-based
line number** (blank lines count) and the message.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
