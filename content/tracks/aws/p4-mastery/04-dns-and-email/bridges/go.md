---
from: go
status: draft
concept: "DNS and email for a service"
from_way: "net/smtp or a mail provider's HTTP API, and net.LookupTXT to debug records."
native_way: "aws-sdk-go-v2's sesv2 client, and Route 53 records declared with the service."
sensei_tip: "`sesv2.NewFromConfig(cfg).SendEmail(ctx, &sesv2.SendEmailInput{ConfigurationSetName: ...})`; read bounces from an SQS queue subscribed to the SNS topic."
---

| Go | AWS |
| --- | --- |
| `net/smtp.SendMail` | `sesv2.SendEmail` |
| `net.LookupTXT("_dmarc.example.com")` | verify DMARC is published |
| a bounce webhook handler | an SQS consumer of SES events |
