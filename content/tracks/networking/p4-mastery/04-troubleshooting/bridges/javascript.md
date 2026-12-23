---
from: javascript
status: draft
concept: "Finding out where the time goes"
from_way: "The Network tab, console.time and a promise that never resolves."
native_way: "The same idea outside the process: split the time by layer and look at the packets."
sensei_tip: "In the browser's Timing tab, 'Waiting (TTFB)' minus one round trip is the server's time: measure the round trip in the 'Initial connection' bar."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| the Timing tab | `curl -w` |
| `NODE_DEBUG=http,net` | `curl -v` |
| a blocked event loop | a quick ACK and a late answer |
| a HAR file | a capture, at the HTTP level |
