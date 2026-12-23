---
from: go
status: draft
concept: "Learning routes from others"
from_way: "Service discovery with Consul or Kubernetes endpoints; memberlist gossips the state."
native_way: "Routers announce what they reach, withdraw it when it fails, and each one decides by itself."
sensei_tip: "GoBGP is a complete BGP daemon and library in Go: two of them in containers are the best laboratory for this lesson."
---

| Go | On the network |
| --- | --- |
| `cmp.Or(cmp.Compare(…), …)` | the steps of the best path |
| `container/heap` | the heart of OSPF's SPF |
| `go.sum` | a ROA: proof of the origin |
| `gobgp global rib` | the routing table of BGP |
