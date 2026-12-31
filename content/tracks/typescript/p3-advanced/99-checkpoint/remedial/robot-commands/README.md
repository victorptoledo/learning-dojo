# Robot Commands

Practice for *Checkpoint 3*. A robot receives commands as text. Three files are yours.

**`vendor/checksum.d.ts`** describes `vendor/checksum.js`, a JavaScript module you must **not**
change. The declarations say `any` everywhere: read the `.js` file and write what `checksum(text)`
and `split(message)` really take and return.

**`commands.ts`** has `CommandSchema`, a zod **discriminated union on `type`**:

| `type` | Other fields |
| --- | --- |
| `move` | `metres`: a number that is not zero |
| `turn` | `direction`: `"left"` or `"right"` |
| `say` | `text`: a string that is not empty |

`Command`, `CommandType` and `CommandOf<T>` are derived from the schema.

**`robot.ts`** has `run(message, handlers)`. A message is `<JSON>#<checksum>`, such as
`{"type":"turn","direction":"left"}#12`. Check in this order and return:

| Situation | Result |
| --- | --- |
| `split` finds no checksum, or it is not the checksum of the JSON text | `{ status: "rejected", reason: "checksum" }` |
| The text is not JSON | `{ status: "rejected", reason: "json" }` |
| The schema refuses it | `{ status: "rejected", reason: "schema" }` |
| Otherwise, the result of the handler for that type | `{ status: "done", reply }` |

`Handlers` is a mapped type with one handler per command type, each receiving **its own** command:
`{ move: (command: CommandOf<"move">) => string; ... }`. To call the right one, `switch` on
`command.type`: each `case` narrows the command.

Import local files with their extension, and types with `import type`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
