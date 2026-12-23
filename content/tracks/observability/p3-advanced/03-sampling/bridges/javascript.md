---
from: javascript
status: draft
concept: "Keep a part of the traces"
from_way: "Math.random() < 0.1 before sending an event to analytics."
native_way: "The browser or the first service decides once, and the flag goes with the request."
sensei_tip: "Error trackers offer sampleRate and tracesSampleRate. Same idea, same trap: at 0.1, nine out of ten bugs have no trace."
---

| JavaScript world | Sampling |
| --- | --- |
| Math.random() | trace ID as a number |
| tracesSampleRate | head sampling |
| buffer and decide on error | tail sampling |
| count * 10 | weights |
