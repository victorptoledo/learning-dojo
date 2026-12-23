---
from: go
status: draft
concept: "Sockets, connections and their errors"
from_way: "net.Dial(\"tcp\", …), net.ListenPacket(\"udp\", …) and errors that wrap a syscall code."
native_way: "A 4-tuple with a state in the kernel, visible with ss, and one event on the wire behind each error."
sensei_tip: "Close resp.Body, and read it to the end first: otherwise http.Transport cannot reuse the connection."
---

| Go | On the network |
| --- | --- |
| `syscall.ECONNREFUSED` | SYN out, RST back |
| `net.Error` with `Timeout() == true` | SYN out, silence |
| `syscall.ECONNRESET` | RST on an open connection |
| `io.ReadFull(conn, buf)` | framing: read exactly N bytes |
| `http.Transport.MaxIdleConnsPerHost` | only 2 by default: raise it in proxies |
