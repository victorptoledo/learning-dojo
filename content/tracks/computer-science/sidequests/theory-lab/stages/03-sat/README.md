SAT is the first NP-complete problem: easy to check, believed hard to solve. A **clause** is a
list of non-zero integers (`3` is x3, `-3` is not x3); a formula is a list of clauses, all of
which must hold.

| Name | Does |
| --- | --- |
| `parse_dimacs(text)` | `(variables, clauses)` from DIMACS CNF: `c` lines are comments, `p cnf <variables> <clauses>` comes first, then literals where `0` ends a clause (a clause may span lines; a last clause without its `0` counts). `ValueError` for a clause before the `p` line, a missing or malformed `p` line, a variable out of range, or a clause count that does not match |
| `check(clauses, assignment)` | `True` when every clause has a true literal; `assignment` is `{variable: bool}`, a missing variable counts as `False` |
| `dpll(clauses, stats=None)` | a satisfying assignment, or `None`; with a `stats` dict, `stats["decisions"]` counts the guesses |
| `coloring_to_cnf(edges, nodes, colors)` | the clauses of "colour nodes `0..nodes-1` with `colors` colours, no edge joining two nodes of the same colour", with variable `node × colors + color + 1` meaning "node has colour color": each node has at least one colour, at most one, and the two ends of each edge differ |
| `color_graph(edges, nodes, colors)` | `{node: colour}` from DPLL on that formula, or `None` |

DPLL: repeat **unit propagation** (a clause of one literal forces it) and **pure literal**
elimination (a literal whose negation appears nowhere can be made true) until neither applies;
an empty clause means this branch fails; no clauses left means satisfied. Otherwise **decide**:
try the smallest remaining variable true, then false (each try is a decision).

> [!TIP]
> A reduction is the whole idea of NP-completeness: one good SAT solver solves colouring,
> scheduling, Sudoku and puzzles you have not met yet.
