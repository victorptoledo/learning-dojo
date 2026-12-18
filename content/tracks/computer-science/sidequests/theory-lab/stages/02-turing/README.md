Add a Turing machine simulator.

**Rules** are text, one per line: `state read -> new_state write move`, where `read` and `write`
are one character and `move` is `L`, `R` or `S` (stay). `#` starts a comment; blank lines are
ignored. A malformed line, a symbol longer than one character, a bad move or a second rule for
the same state and symbol are a `ValueError` whose message starts with `line <n>:` (and says
`move`, or `a second rule`, for those).

| Name | Does |
| --- | --- |
| `Run(status, steps, tape, head)` | a dataclass |
| `TuringMachine(rules, start="q0", accept=("halt",), blank="_")` | parses the rules |
| `.run(tape, max_steps=10_000)` | writes the input from cell 0, head on cell 0, and steps until it stops |

Each step: in an accepting state, stop with `"accepted"`; with no rule for the state and the
symbol under the head, stop with `"rejected"`; after `max_steps` steps, stop with `"limit"`;
otherwise write, move and change state. The tape is unbounded both ways (cells left of 0
exist). The returned `tape` is the text from the leftmost to the rightmost non-blank cell
(blanks between them included), `""` when all blank; `head` is the head's cell.

**Your machine:** `BINARY_INCREMENT`, a rules text that adds one to the binary number on the
tape (head on its first digit) and halts in `halt`: `1011` becomes `1100`, `111` becomes
`1000`, an empty tape becomes `1`.

> [!NOTE]
> The step limit is not a shortcut: by the halting problem, no simulator can tell in general
> whether a machine will stop. `"limit"` means "did not halt yet", never "loops forever".
