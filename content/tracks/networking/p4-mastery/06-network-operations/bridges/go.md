---
from: go
status: draft
concept: "Running a network like software"
from_way: "go test, a pull request, a pipeline, and a rollback to the previous image."
native_way: "The same discipline for routes and rules: checks before, small steps, and a way back that does not need the network."
sensei_tip: "Terraform providers and Prometheus exporters are written in Go: snmp_exporter and blackbox_exporter cover the first two rows of the table."
---

| Go | On the network |
| --- | --- |
| table tests over `netip.Prefix` | check overlaps before the change |
| `terraform plan` | what will change in the network |
| `blackbox_exporter` | a probe from outside |
| `context.WithTimeout` and a rollback | commit confirmed |
