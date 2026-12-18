Generate the threats of a system from its data-flow diagram.

A **model** is a dict: `elements` (name → kind: `external`, `process`, `store` or `log`),
`boundaries` (zone name → the elements inside it) and `flows` (`{"name", "from", "to"}`).

| Name | Does |
| --- | --- |
| `CATEGORIES` | the six STRIDE letters and their names (given) |
| `PER_ELEMENT` | which letters apply to each kind (given): an external entity can be spoofed and can deny its actions; a process is open to all six; a store to tampering, disclosure and denial of service; a log also to repudiation; a flow to tampering, disclosure and denial of service |
| `threats(model)` | a list of `{"id": "<element>:<letter>", "element", "category"}` |
| `open_threats(model, mitigations)` | the threats whose id has no mitigation (a missing or empty text) |

`threats` goes through the elements in the model's order, each with its letters in
`PER_ELEMENT` order, then the flows in order. A flow gets threats only when it **crosses a trust
boundary**: its two ends are in different zones (an element in no zone is in the same unnamed
zone as every other such element). An element kind not in the table (or `flow`) is a
`ValueError` with "unknown kind"; a flow from or to a name that is not an element is a
`ValueError` with "unknown element 'name'".

> [!NOTE]
> STRIDE per element gives a complete list to work through, not a ranking. Ranking is the next
> stage.
