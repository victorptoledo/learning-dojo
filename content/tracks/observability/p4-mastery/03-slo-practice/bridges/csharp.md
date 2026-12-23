---
from: csharp
status: draft
concept: "Objectives beyond the simple case"
from_way: "Azure's SLA table, multiplied by hand for your architecture."
native_way: "Your own objective, limited by hard dependencies and improved by making them soft."
sensei_tip: "The provider's SLA is what they refund, and not what they deliver. Measure what you actually get."
---

| C# world | SLOs |
| --- | --- |
| composite SLA | chain of hard dependencies |
| Polly fallback | soft dependency |
| Hangfire job | on-time SLI |
| availability test | synthetic probe |
