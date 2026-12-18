---
from: csharp
status: draft
concept: "DNS and email for a service"
from_way: "System.Net.Mail.SmtpClient or MailKit against an Exchange server, and DNS in Azure DNS."
native_way: "AWSSDK.SimpleEmailV2's SendEmailAsync, and Route 53 hosted zones."
sensei_tip: "Azure DNS zones and alias records map one to one to Route 53's; for mail, register IAmazonSimpleEmailServiceV2 in DI and always pass ConfigurationSetName."
---

| .NET / Azure | AWS |
| --- | --- |
| Azure DNS zone | Route 53 hosted zone |
| Azure DNS alias record | Route 53 alias record |
| MailKit `SmtpClient` | `SendEmailAsync` on SES v2 |
