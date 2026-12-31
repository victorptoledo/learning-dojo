# Book Loans

Practice for *Checkpoint 1*. A library writes one loan per line: `member; title; days`. Write
`loans.py`.

`Loan(member, title, days)` is a frozen dataclass, already written, with no validation.

| Function | Returns |
| --- | --- |
| `parse_loan(line) -> Loan` | The loan of one line, with spaces around each field removed. Raises `ValueError` when there are not exactly three fields, the member or the title is blank, or `days` is not a whole number of at least 0 |
| `read_loans(lines) -> tuple[list[Loan], list[int]]` | The loans that parse, in order, and the **line numbers** (from 1) of the lines that do not. Blank lines are skipped, but they count as lines |
| `titles_by_member(loans) -> dict[str, list[str]]` | Each member mapped to the titles they have, sorted; the members in alphabetical order |
| `late(loans, *, limit=14) -> list[tuple[str, int]]` | `(title, days over the limit)` for each loan kept longer than `limit` days, the latest first; ties by title |

```python
loans, bad = read_loans(["Ada; Dune; 20", "", "Alan; Emma", "Ada; Circe; 3"])
loans                     # [Loan('Ada', 'Dune', 20), Loan('Ada', 'Circe', 3)]
bad                       # [3]
titles_by_member(loans)   # {'Ada': ['Circe', 'Dune']}
late(loans)               # [('Dune', 6)]
```

Tools: `str.split`, `int()`, `raise ValueError(...)`, `enumerate(..., start=1)`,
`dict.setdefault` or `defaultdict`, `sorted` with a tuple key.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
