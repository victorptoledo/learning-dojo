---
from: java
status: draft
concept: "Sockets, connections and their errors"
from_way: "Socket and ServerSocket for TCP, DatagramSocket for UDP, and exceptions with short messages."
native_way: "A 4-tuple with a state in the kernel, visible with ss, and one event on the wire behind each exception."
sensei_tip: "HttpClient has no connect timeout unless you set one in its builder, and the request timeout is separate: set both."
---

| Java | On the network |
| --- | --- |
| `ConnectException: Connection refused` | SYN out, RST back |
| `HttpConnectTimeoutException` | SYN out, silence |
| `SocketException: Connection reset` | RST on an open connection |
| a `Socket` outside try-with-resources | CLOSE_WAIT that grows |
| `readFully(buffer)` | framing: read exactly N bytes |
