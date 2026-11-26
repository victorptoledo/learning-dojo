# Editor Commands (Python)

`TextEditor` supports undo by copying the whole text before every edit and keeping a list of
history strings in step by hand. There is no redo, every new kind of edit has to remember all
three chores, and nothing can be grouped into one undoable step.

Refactor it to the **Command** pattern: each edit is an object that knows how to run and how
to undo itself, an `Editor` (the invoker) keeps the undo and redo stacks, and a `Macro` (a
**composite** command) groups commands into one step. `TextEditor` keeps its methods for its
callers, gains `redo()`, and becomes a thin layer over `Editor`.

The visible tests pin today's behaviour of `TextEditor` and pass before you start.

## The target design

| Module | What it holds |
| --- | --- |
| `document.py` | `Document`, the receiver: `insert(at, fragment)`, `delete(at, length) -> str` (returns what it removed), `text()`, `replace_with(new_text)`. Out-of-range positions raise `IndexError` and change nothing. |
| `command.py` | `Command`, a `@runtime_checkable` `Protocol` with `execute(document)`, `undo(document)` and `describe() -> str` |
| `commands.py` | `Insert(at, fragment)` (a frozen dataclass, `"insert <length>"`); `Delete(at, length)`, which remembers what it removed so undo restores exactly that (`"delete <length>"`); `ReplaceAll(target, replacement)` (`"replace <target>-><replacement>"`); `Macro(name, steps)`, which runs the steps in order, undoes them in reverse, undoes the steps already run and re-raises if one fails, and describes itself by its name |
| `editor.py` | `Editor`: `run(command)`, `undo()`, `redo()`, `text()`, `history()` (descriptions of the commands in effect, oldest first) |

Rules for `Editor`:

- `run` executes the command; only if it succeeds is it recorded, and the redo stack is
  cleared.
- `undo` with nothing to undo raises `EditorError("nothing to undo")`; `redo` with nothing to
  redo raises `EditorError("nothing to redo")`.
- `Editor` never copies the text: no strings among its attributes, no snapshots. Commands undo
  themselves.

## What the grading tests check

- The old `TextEditor` behaviour, plus `redo()`.
- Undo and redo in both directions, the redo stack cleared by a new command, and failed
  commands not recorded.
- A command the grader writes (it upper-cases the text) runs and undoes through your `Editor`
  without any change to it.
- Macros undo and redo as one step and roll back when a step fails.
- `Editor` holds no text (no `str`, no list of `str`), and `editor.py` has no `match`,
  `isinstance` or `str(...)`; `text_editor.py` no longer mentions snapshots.
