A diagram drawn in a drawing tool is out of date the week after. Keep it as text next to the
code, and check it against the dependencies the code really has, as fitness functions do. Write
`DocsDrift`, with static methods.

**`parseRelations(dsl)`** reads relationship lines in the style of the Structurizr DSL:
`web -> api "Calls" "JSON/HTTPS"`. The technology is optional, and names are letters, digits, `_`
and `-`, starting with a letter. Blank lines and `//` comments are skipped, and spaces around a
line do not matter.

- It returns the `Edge(from, to)`s, in file order, each with its description.
- Any other line is an `IllegalArgumentException`: `line 2: expected a -> b "description"`.
- A relationship documented twice is one too: `line 2: a -> b is already documented`.

**`compare(documented, actual, ignored)`** compares the diagram with the edges found in the code
and returns the findings, sorted:

- `undocumented: api -> cache` for an edge in the code but not in the diagram, unless its
  target is in `ignored` (logging libraries nobody draws);
- `stale: api -> legacy-erp ("Sends invoices")` for an edge in the diagram but no longer in the
  code.

**`arc42Gaps(sections, audience)`** checks an arc42 document, given as its sections by number
from 1 to 12 (names in `ARC42`), for one audience from `AUDIENCES`:

- A section counts as missing when it is absent, blank, `TODO` or `TBD`, in any case.
- Each missing section gives `section 7 (deployment view) is missing for operations`, in the
  audience's order.
- An unknown audience is an `IllegalArgumentException`.

> [!TIP]
> Run `compare` in the build, with the same dependency graph your fitness functions use: a pull
> request that adds a dependency then has to update the diagram in the same review.
