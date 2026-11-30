# Editor Commands (Go)

`TextEditor` supports undo by copying the whole text before every edit and keeping a slice of
history strings in step by hand. There is no redo, every new kind of edit has to remember all
three chores, and nothing can be grouped into one undoable step.

Refactor it to the **Command** pattern: each edit is a value that knows how to run and how to
undo itself, an `Editor` (the invoker) keeps the undo and redo stacks, and a `Macro` (a
**composite** command) groups commands into one step. `TextEditor` keeps its methods for its
callers, gains `Redo()`, and becomes a thin layer over `Editor`.

The visible tests pin today's behaviour of `TextEditor` and pass before you start.

## The target design

| File | What it holds |
| --- | --- |
| `document.go` | `Document`, the receiver: `Insert(at, fragment) error`, `Delete(at, length) (string, error)` (returns what it removed), `Text()`, `ReplaceWith(text)`. Out-of-range positions return an error wrapping `ErrOutOfRange` and change nothing. |
| `commands.go` | `type Command interface { Execute(*Document) error; Undo(*Document); Describe() string }`; `Insert{At, Fragment}` (a value, `"insert <length>"`); `*Delete{At, Length}`, which remembers what it removed in an unexported field so undo restores exactly that (`"delete <length>"`); `*ReplaceAll{Target, Replacement}` (`"replace <target>-><replacement>"`); `NewMacro(name, steps...) *Macro`, which runs the steps in order, undoes them in reverse, undoes the steps already run and returns the error if one fails, and describes itself by its name |
| `editor.go` | `NewEditor() *Editor`: `Run(command) error`, `Undo() error`, `Redo() error`, `Text()`, `History()` (descriptions of the commands in effect, oldest first) |

Rules for `Editor`:

- `Run` executes the command; only if it succeeds is it recorded, and the redo stack is
  cleared.
- `Undo` with nothing to undo returns `ErrNothingToUndo`; `Redo` with nothing to redo returns
  `ErrNothingToRedo`.
- `Editor` never copies the text: no `string` or `[]string` fields, no snapshots. Commands undo
  themselves.

## What the grading tests check

- The old `TextEditor` behaviour, plus `Redo()`.
- Undo and redo in both directions, the redo stack cleared by a new command, and failed
  commands not recorded.
- A command the grader writes (it upper-cases the text) runs and undoes through your `Editor`
  without any change to it.
- Macros undo and redo as one step and roll back when a step fails.
- `Editor` has no `string` or `[]string` field, `editor.go` has no `switch` or type assertion,
  and `text_editor.go` no longer mentions snapshots.
- `go vet` and `gofmt` are happy.
