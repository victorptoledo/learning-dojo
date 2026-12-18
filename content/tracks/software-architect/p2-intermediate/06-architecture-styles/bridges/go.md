---
from: go
status: draft
concept: "Architecture styles"
from_way: "A main.go that grows into one service doing everything."
native_way: "Pipelines with goroutines and channels, plug-ins as separate processes, services where team boundaries need them."
sensei_tip: "HashiCorp's go-plugin runs each plugin as a separate process talking gRPC: crash isolation for a microkernel, which Terraform providers use."
---

| Style | Go example |
| --- | --- |
| pipeline | goroutines connected by channels |
| microkernel | go-plugin (Terraform providers), Caddy modules |
| client-server | `net/http` servers and clients |
| event-driven | NATS consumers |
| service-based | a few coarse services sharing a database |
