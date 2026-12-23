---
from: javascript
status: draft
concept: "Sockets, connections and their errors"
from_way: "net and dgram in Node.js, an http.Agent for reuse, and errors with a code."
native_way: "A 4-tuple with a state in the kernel, visible with ss, and one event on the wire behind each code."
sensei_tip: "A 'data' event is not a message: it is whatever arrived. Keep a buffer and cut complete messages from it."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `ECONNREFUSED` | SYN out, RST back |
| `ETIMEDOUT` | SYN out, silence |
| `ECONNRESET` | RST on an open connection |
| `new http.Agent({ keepAlive: true })` | connections reused |
| `AbortSignal.timeout(3000)` | the timeout that fetch lacks |
