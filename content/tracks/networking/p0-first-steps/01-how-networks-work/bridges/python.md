---
from: python
status: draft
concept: "From a function call to packets"
from_way: "requests.get() returns a Response, and a ConnectionError hides everything below it."
native_way: "One call becomes a DNS lookup, a TCP and a TLS handshake and dozens of packets, each with four headers."
sensei_tip: "The socket module is a thin layer over the operating system: a ten-line client with socket.create_connection shows you what requests does first."
---

| Python | On the network |
| --- | --- |
| `requests.get(url)` | the application layer |
| `socket.create_connection((host, port))` | transport and internet layers |
| `socket.getaddrinfo(host, port)` | names to addresses (DNS) |
| `requests.exceptions.Timeout` | some packet, in some direction, did not arrive in time |
