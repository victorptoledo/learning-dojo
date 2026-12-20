---
from: go
status: draft
concept: "Provisioning"
from_way: "Shipping a single static binary and a systemd unit."
native_way: "The same binary on a server described by Terraform, hardened by cloud-init and configured by Ansible."
sensei_tip: "Terraform itself is written in Go, and so are its providers; a Go binary fits immutable servers well: bake it into an image and replace the VM to deploy."
---

| Go habit | Provisioning |
| --- | --- |
| `scp` the binary | Ansible `copy` or an image |
| hand-written unit file | `template` + `service` modules |
| `-ldflags -X version` | the version in the image name |
