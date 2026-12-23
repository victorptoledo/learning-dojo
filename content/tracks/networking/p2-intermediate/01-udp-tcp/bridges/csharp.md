---
from: csharp
status: draft
concept: "Sockets, connections and their errors"
from_way: "TcpClient, UdpClient and SocketException with an error code."
native_way: "A 4-tuple with a state in the kernel, visible with ss, and one event on the wire behind each code."
sensei_tip: "Creating an HttpClient per request leaves a TIME_WAIT for each one until the ports run out: use IHttpClientFactory or a single instance."
---

| C# | On the network |
| --- | --- |
| `SocketError.ConnectionRefused` | SYN out, RST back |
| `SocketError.TimedOut` | SYN out, silence |
| `SocketError.ConnectionReset` | RST on an open connection |
| `stream.ReadExactlyAsync(buffer)` | framing: read exactly N bytes |
| `SocketsHttpHandler.PooledConnectionLifetime` | how long a reused connection lives |
