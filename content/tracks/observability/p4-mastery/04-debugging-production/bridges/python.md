---
from: python
status: draft
concept: "Debug with evidence"
from_way: "A notebook with value_counts(normalize=True) for the failed rows."
native_way: "The same for bad and good, subtracted, over every column."
sensei_tip: "value_counts on the failures alone is the trap. Always put the good rows beside it."
---

| Python world | Debugging production |
| --- | --- |
| value_counts(normalize=True) | shares per group |
| bad - good, sort_values() | ranking of attributes |
| df.query | filter |
| pdb.post_mortem | trace of a failed request |
