---
from: go
status: draft
concept: "Debug with evidence"
from_way: "kill -QUIT for the goroutine dump, and read."
native_way: "Save the dump, roll back, and then compare good and bad events in peace."
sensei_tip: "A thousand goroutines blocked on the same line is a comparison too: they share a stack. Count stacks, do not read them one by one."
---

| Go world | Debugging production |
| --- | --- |
| SIGQUIT dump | evidence to save first |
| sort | uniq -c | shares by value |
| git log --since | timeline of changes |
| a table test | hypotheses with predictions |
