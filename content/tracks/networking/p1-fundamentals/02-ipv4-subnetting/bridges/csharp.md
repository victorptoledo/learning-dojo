---
from: csharp
status: draft
concept: "Addresses, prefixes and ranges"
from_way: "IPNetwork is in System.Net since .NET 8, next to IPAddress."
native_way: "The same arithmetic that routers do, with names."
sensei_tip: "IPAddress.Parse(\"10.1\") is valid and means 10.0.0.1: use the strict four-number form when you read user input."
---

| C# | On the network |
| --- | --- |
| `IPNetwork.Parse("10.0.5.64/26")` | a subnet; host bits set is an error |
| `network.Contains(address)` | is it my neighbour? |
| `network.PrefixLength` | `/26` |
| `UnicastIPAddressInformation.IPv4Mask` | the mask of an interface |
