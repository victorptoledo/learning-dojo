---
from: csharp
status: draft
concept: "Network security"
from_way: "RDP and SQL Server reachable across the whole office network."
native_way: "Segmented zones, Windows Firewall and cloud security groups with default deny, and admin access through a bastion or zero trust gateway."
sensei_tip: "Kestrel's ListenLocalhost or a specific endpoint in configuration avoids binding to every interface; ServerCertificateCustomValidationCallback returning true disables MITM protection."
---

| .NET world | Network security |
| --- | --- |
| RDP 3389 to servers | bastion or zero trust access with MFA |
| SQL Server 1433 | only from the application zone |
| Windows Firewall rules | host-level default deny |
| `HttpClientHandler` validation callback | never trust all certificates |
