---
from: java
status: draft
concept: "From a function call to packets"
from_way: "HttpClient.send() returns an HttpResponse, and an IOException hides everything below it."
native_way: "One call becomes a DNS lookup, a TCP and a TLS handshake and dozens of packets, each with four headers."
sensei_tip: "Run your program with -Djdk.httpclient.HttpClient.log=requests,headers and compare it with curl -v: you see where the application layer ends."
---

| Java | On the network |
| --- | --- |
| `URI.create("https://…")` | name, port and protocol: the application layer |
| `Socket(host, port)` | transport and internet layers |
| `NetworkInterface.getNetworkInterfaces()` | the link layer: interfaces and MAC addresses |
| `HttpTimeoutException` | some packet, in some direction, did not arrive in time |
