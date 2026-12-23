---
from: javascript
status: draft
concept: "Why a transfer is slow"
from_way: "You see a slow stream and look for the reason in your code."
native_way: "ss -ti shows the window, the round trip and the retransmissions of that very connection."
sensei_tip: "Backpressure in Node.js streams reaches the wire: if you pause reading, the receive window closes and the sender stops."
---

| JavaScript / TypeScript | On the network |
| --- | --- |
| `stream.pause()` | a receive window that closes |
| `write()` returns false, wait for `drain` | the send buffer is full |
| `socket.setNoDelay(true)` | turn off Nagle |
| `highWaterMark` | the size of the window, in your program |
