---
from: java
status: draft
concept: "Why a transfer is slow"
from_way: "You see a slow InputStream and look for the reason in your code."
native_way: "ss -ti shows the window, the round trip and the retransmissions of that very connection."
sensei_tip: "setReceiveBufferSize fixes the buffer and turns off the automatic tuning of Linux: leave it alone unless you have measured."
---

| Java | On the network |
| --- | --- |
| `BufferedOutputStream` and one `flush()` | whole messages, no Nagle delay |
| `socket.setTcpNoDelay(true)` | turn off Nagle |
| a slow consumer of a `BlockingQueue` | a receive window that closes |
| `Semaphore` permits | bytes allowed in flight |
