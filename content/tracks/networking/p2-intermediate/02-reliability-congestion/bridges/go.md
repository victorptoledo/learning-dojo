---
from: go
status: draft
concept: "Why a transfer is slow"
from_way: "You see a slow io.Copy and look for the reason in your code."
native_way: "ss -ti shows the window, the round trip and the retransmissions of that very connection."
sensei_tip: "Go sets TCP_NODELAY by default, so many small Writes become many small packets: wrap the connection in a bufio.Writer."
---

| Go | On the network |
| --- | --- |
| `bufio.NewWriter(conn)` and `Flush()` | whole messages in few packets |
| a full buffered channel | a receive window that closes |
| `conn.SetNoDelay(false)` | turn Nagle back on |
| `golang.org/x/time/rate` | limiting yourself before the network does |
