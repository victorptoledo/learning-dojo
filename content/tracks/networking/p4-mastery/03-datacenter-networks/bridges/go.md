---
from: go
status: draft
concept: "The network under your deployment"
from_way: "You deploy a static binary, and 'the network' is a flag with a hostname."
native_way: "Overlays, hashes, NAT and filters stand between that name and the other process."
sensei_tip: "grpc-go with dns:/// and a headless Service balances per call in the client, which a ClusterIP cannot do."
---

| Go | On the network |
| --- | --- |
| `fnv.New32a()` and `% n` | ECMP choosing a path |
| an interface value | a Service: a name with implementations behind |
| `cilium/ebpf` | loading eBPF programs from Go |
| `errgroup` with parallel calls | one round trip instead of many |
