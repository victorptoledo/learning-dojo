---
from: csharp
status: draft
concept: "From a function call to packets"
from_way: "HttpClient.GetAsync() returns a response, and HttpRequestException hides everything below it."
native_way: "One call becomes a DNS lookup, a TCP and a TLS handshake and dozens of packets, each with four headers."
sensei_tip: "Read the InnerException: a SocketException carries the error code of the layer that failed, which the outer message does not show."
---

| C# | On the network |
| --- | --- |
| `HttpClient.GetAsync(url)` | the application layer |
| `new TcpClient(host, port)` | transport and internet layers |
| `Dns.GetHostAddressesAsync(host)` | names to addresses |
| `SocketException.SocketErrorCode` | which of the lower layers failed |
