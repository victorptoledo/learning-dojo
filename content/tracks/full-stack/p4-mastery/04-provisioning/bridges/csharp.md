---
from: csharp
status: draft
concept: "Provisioning"
from_way: "Azure Resource Manager or Bicep templates, Desired State Configuration, IIS."
native_way: "Terraform for any cloud, cloud-init and Ansible on Linux, nginx in front of Kestrel."
sensei_tip: "Ansible is close to PowerShell DSC: both declare the desired state and only change what differs."
---

| Microsoft stack | Provisioning here |
| --- | --- |
| Bicep, ARM | Terraform |
| PowerShell DSC | Ansible |
| IIS reverse proxy | nginx in front of Kestrel |
| VM extensions | cloud-init |
