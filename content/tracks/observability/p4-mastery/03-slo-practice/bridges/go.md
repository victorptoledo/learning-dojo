---
from: go
status: draft
concept: "Objectives beyond the simple case"
from_way: "context.WithTimeout on each call and a hope that it is enough."
native_way: "A deadline for the journey, and a decision about each dependency: fail or degrade."
sensei_tip: "errgroup cancels everything when one call fails, which makes all dependencies hard. Handle the soft ones apart."
---

| Go world | SLOs |
| --- | --- |
| errgroup | hard dependencies |
| select with a default answer | soft dependency |
| a ticker that probes | synthetic requests |
| last success timestamp | freshness |
