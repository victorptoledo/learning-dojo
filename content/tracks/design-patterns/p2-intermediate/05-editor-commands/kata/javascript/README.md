# Editor Commands (TypeScript)

`TextEditor` supports undo by copying the whole text before every edit and keeping a list of
history strings in step by hand. There is no redo, every new kind of edit has to remember all
three chores, and nothing can be grouped into one undoable step.

Refactor it to the **Command** pattern: each edit is an object that knows how to run and how
to undo itself, an `Editor` (the invoker) keeps the undo and redo stacks, and a `Macro` (a
**composite** command) groups commands into one step. `TextEditor` keeps its methods for its
callers, gains `redo()`, and becomes a thin layer over `Editor`.

The visible tests pin today's behaviour of `TextEditor` and pass before you start.

## The target design

| Module | What it exports |
| --- | --- |
| `document.ts` | `class Document`, the receiver: `insert(at, fragment)`, `delete(at, length): string` (returns what it removed), `text()`, `replaceWith(newText)`. Out-of-range positions throw a `RangeError` and change nothing. |
| `command.ts` | `interface Command { execute(document: Document): void; undo(document: Document): void; describe(): string }` |
| `commands.ts` | `Insert(at, fragment)` (`"insert <length>"`); `Delete(at, length)`, which remembers what it removed so undo restores exactly that (`"delete <length>"`); `ReplaceAll(target, replacement)` (`"replace <target>-><replacement>"`); `Macro(name, steps)`, which runs the steps in order, undoes them in reverse, undoes the steps already run and rethrows if one fails, and describes itself by its name. Each `implements Command`. |
| `editor.ts` | `class Editor`: `run(command)`, `undo()`, `redo()`, `text()`, `history()` (descriptions of the commands in effect, oldest first) |

Rules for `Editor`:

- `run` executes the command; only if it succeeds is it recorded, and the redo stack is
  cleared.
- `undo` with nothing to undo throws `EditorError("nothing to undo")`; `redo` with nothing to
  redo throws `EditorError("nothing to redo")`.
- `Editor` never copies the text: no strings among its fields, no snapshots. Commands undo
  themselves.

## What the grading tests check

- The old `TextEditor` behaviour, plus `redo()`.
- Undo and redo in both directions, the redo stack cleared by a new command, and failed
  commands not recorded.
- A command the grader writes (it upper-cases the text) runs and undoes through your `Editor`
  without any change to it.
- Macros undo and redo as one step and roll back when a step fails.
- `Editor` holds no text (no string, no array of strings) and has no `instanceof`, `switch`
  or `toString()`; `textEditor.ts` no longer mentions snapshots.
