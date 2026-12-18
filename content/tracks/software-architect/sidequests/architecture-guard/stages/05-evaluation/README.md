Write `Evaluation`, a lightweight architecture evaluation in the spirit of ATAM.

`Scenario(id, attribute, text, importance, difficulty)`, ranked `H`, `M` or `L` (anything else
is an `IllegalArgumentException`). `Decision(id, name, effects)`: scenario id → `+1` (supports)
or `-1` (hurts); other values are refused. `scenario(...)` refuses a duplicate id;
`decision(...)` refuses an unknown scenario.

**Priority**: importance first, then difficulty, H before M before L; ties by id.

| Method | Returns |
| --- | --- |
| `utilityTree()` | attribute (sorted) → its scenarios by priority, as `(H,M) S1` |
| `risks()` | for each **important** (H) scenario by priority: `S7 (observability) has no decision supporting it` when none supports it, then `S1 (performance) is hurt by D1` (the hurting decisions, in the order added, joined by `, `) |
| `tradeoffs()` | each decision, in order, that supports some attribute and hurts another: `D1 <name>: favours availability over performance` (attributes sorted, joined by `, `) |
| `sensitivityPoints()` | for each decision (sorted by id) that is the **only** one affecting some scenarios: `D1 alone decides S2` (those scenarios in order added) |

> [!NOTE]
> Risks are what the evaluation exists to find; tradeoff points are where you will argue; a
> sensitivity point is a single decision that one quality depends on, so it deserves an ADR.
