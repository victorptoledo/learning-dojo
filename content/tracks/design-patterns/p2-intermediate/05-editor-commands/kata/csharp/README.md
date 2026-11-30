# Editor Commands (C#)

`TextEditor` supports undo by copying the whole text before every edit and keeping a list of
history strings in step by hand. There is no redo, every new kind of edit has to remember all
three chores, and nothing can be grouped into one undoable step.

Refactor it to the **Command** pattern: each edit is an object that knows how to run and how
to undo itself, an `Editor` (the invoker) keeps the undo and redo stacks, and a `Macro` (a
**composite** command) groups commands into one step. `TextEditor` keeps its members for its
callers, gains `Redo()`, and becomes a thin layer over `Editor`.

The visible tests pin today's behaviour of `TextEditor` and pass before you start.

## The target design

| Type | What it does |
| --- | --- |
| `sealed class Document` | the receiver: `Insert(int at, string fragment)`, `string Delete(int at, int length)` (returns what it removed), `string Text`, `ReplaceWith(string newText)`. Out-of-range positions throw `ArgumentOutOfRangeException` and change nothing. |
| `interface ICommand` | `void Execute(Document)`, `void Undo(Document)`, `string Describe()` |
| `Insert(int At, string Fragment)` | a record; describes itself as `"insert <length>"` |
| `Delete(int at, int length)` | remembers what it removed so undo restores exactly that; `"delete <length>"` |
| `ReplaceAll(string target, string replacement)` | `"replace <target>-><replacement>"` |
| `Macro(string name, IReadOnlyList<ICommand> steps)` | runs the steps in order and undoes them in reverse; if a step throws, undoes the steps already run and rethrows; describes itself by its name |
| `sealed class Editor` | `Run(ICommand)`, `Undo()`, `Redo()`, `string Text`, `IReadOnlyList<string> History` (descriptions of the commands in effect, oldest first) |

Rules for `Editor`:

- `Run` executes the command; only if it succeeds is it recorded, and the redo stack is
  cleared.
- `Undo` with nothing to undo throws `InvalidOperationException("nothing to undo")`; `Redo`
  with nothing to redo throws `InvalidOperationException("nothing to redo")`.
- `Editor` never copies the text: no `string` fields, no snapshots. Commands undo themselves.

## What the grading tests check

- The old `TextEditor` behaviour, plus `Redo()`.
- Undo and redo in both directions, the redo stack cleared by a new command, and failed
  commands not recorded.
- A command the grader writes (it upper-cases the text) runs and undoes through your `Editor`
  without any change to it.
- Macros undo and redo as one step and roll back when a step fails.
- `Editor` has no field holding a `string` (or a collection of them) and no `is` checks,
  `switch` or `ToString()`; `TextEditor.cs` no longer mentions snapshots.
