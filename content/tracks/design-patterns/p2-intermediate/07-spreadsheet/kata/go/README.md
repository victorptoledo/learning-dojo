# Spreadsheet (Go)

Build a small spreadsheet engine. Each part of it is the natural home of one pattern, and the
grading tests check the behaviour **and** that the pattern is there. The starter declares the
public API the tests use; everything else is yours to design. Files go in the kata folder (package `sheet`).

| Part | Pattern | What the tests look for |
| --- | --- | --- |
| formulas | **Interpreter** | each kind of expression is its own type |
| ranges | **Iterator** | names computed as you walk, no stored list |
| the sheet | **Mediator** | cells never hold other cells; the sheet coordinates |
| undo points | **Memento** | snapshots nobody but the sheet can read |
| styles | **Flyweight** | one shared, immutable object per distinct look |
| reports | **Bridge** | what a report shows and how it is written vary apart |

## 1. Formulas (Interpreter)

`Parse(text string) (Expr, error)`: an `type Expr interface { Eval(cells func(name string) float64) float64; Refs() []string }` (`Refs` lists each cell once, in any order). The grammar, with spaces allowed between tokens:

```text
expr   := term (("+" | "-") term)*          left to right
term   := factor (("*" | "/") factor)*      binds tighter than + and -
factor := number | ref | "SUM(" ref ":" ref ")" | "(" expr ")"
number := digits, optionally "." digits     (12, 2.5; not "1.")
ref    := one capital letter A-Z, then a row 1-99   (A1, Z99; not a1, AA1, A0, A100)
```

`SUM(B1:C2)` adds every cell of the range; its references are all those cells. Anything else
must return an error. Division by zero is not tested.

Make a number, a reference, an operation and a `SUM` four different types that implement
`Expr`, each evaluating itself: that is the Interpreter pattern.

## 2. Ranges (Iterator)

`ParseRange("A1:C2") (Range, error)` returns a `Range` struct whose `All() iter.Seq[string]` yields the names, walking the names row by row: `A1:C2` gives `A1 B1 C1 A2 B2 C2`. The first cell
must be the top-left one (`C2:A1` and `A2:A1` are errors). Every walk starts again from the
first cell. Compute each name as you go: a range of `A1:Z99` should not hold 2,574 strings.

## 3. The sheet (Mediator)

`*Sheet`, created with `New()`:

- `Set(name, input string) ([]string, error)`: the input is a number (`2`, `-3.5`; no exponents), a formula starting with `=`
  (`=A1*3`), or `""` to clear the cell. It returns the cells whose **value changed**, the set
  cell included, each one after the cells it depends on (so `A1` first, `D1` last in
  `A1 → B1, C1 → D1`). A cell whose value stays the same is not listed. A bad name, a bad
  input, or a formula that would make a **cycle** (a cell that depends on itself, directly or
  through others, `SUM` ranges included) must return an error and leave the sheet unchanged.
- `Value(name string) float64`: the value; an empty cell is `0`.
- `Input(name string) string`: what was typed, or `""`.

Keep each cell as an exported struct `Cell`: its input, its parsed formula and its value. **A cell never holds
another cell or the sheet**: when a cell changes, the sheet finds who depends on it and
recalculates them in order. That is the Mediator.

## 4. Undo points (Memento)

`Save() *Snapshot` and `Restore(*Snapshot)`. A snapshot brings back every input and style; after a
restore, formulas still follow their inputs, and the same snapshot can be restored again
later. Make it a `type Snapshot struct` with only unexported fields and no exported methods.

## 5. Styles (Flyweight)

`type Style struct` with unexported fields and the getters `Bold()` and `Color()` (given); cells share `*Style` pointers. `SetStyle(name string, bold bool, color string) error` and `StyleOf(name string) *Style`: an unstyled cell has the plain style
(not bold, `"black"`). Cells that look the same must get **the same object**, and
`DistinctStyles() int` counts the distinct styles created so far, the plain one included: styling
all 2,574 cells of `A1:Z99` with two looks leaves 3.

## 6. Reports (Bridge)

`type Format interface { Table(header []string, rows [][]string) string }`, `CSV{}`, `Markdown{}`:

- CSV joins cells with `,` and ends each line with `\n`; a cell containing `,`, `"` or a line
  break is wrapped in `"` with inner quotes doubled.
- Markdown writes `| a | b |` lines, a `| --- | --- |` rule after the header, and escapes `|`
  in a cell as `\|`.

`NewValuesReport(format)` and `NewFormulasReport(format)`, each with `Render(*Sheet, Range) string`. The header is `#` and the column letters; each row starts with its row
number. Values are written with `FormatNumber(float64)` (given: `6`, `2.5`); formulas with the input.

```text
#,A,B
1,2,6
2,2.5,0
```

There are two reports and two formats, and the tests add a third format of their own: both constructors return the same `*Report` type, which holds the `Format` in a field of type `Format` and a small function (or interface) for what a cell shows.

## Running

`go test ./...` runs the visible tests (3). The hidden tests (21, some with several cases) cover
every section above, including the structure of each pattern.
