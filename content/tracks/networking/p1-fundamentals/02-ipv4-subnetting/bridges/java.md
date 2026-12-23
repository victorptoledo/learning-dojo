---
from: java
status: draft
concept: "Addresses, prefixes and ranges"
from_way: "InetAddress holds an address, but the JDK has no type for a subnet: people reach for Spring or Guava."
native_way: "An address with a prefix is a number and a mask; membership is one AND and one comparison."
sensei_tip: "ServerSocket binds to 0.0.0.0 by default, which is every interface, not the network address of anything."
---

| Java | On the network |
| --- | --- |
| `InetAddress.getByName("10.0.5.77").getAddress()` | the 4 bytes |
| `InterfaceAddress.getNetworkPrefixLength()` | the prefix, `/26` |
| Spring Security's `IpAddressMatcher` | is this address inside this CIDR? |
| `(ip & mask) == network` | what every router does |
