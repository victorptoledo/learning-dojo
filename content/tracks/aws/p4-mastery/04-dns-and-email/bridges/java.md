---
from: java
status: draft
concept: "DNS and email for a service"
from_way: "Spring Mail with an SMTP server configured in application.yml, and DNS handled by another team."
native_way: "SES v2 through the AWS SDK (or SES's SMTP interface for Spring Mail), and Route 53 records in the same template as the service."
sensei_tip: "Keep Spring's JavaMailSender and point it at SES's SMTP endpoint with SMTP credentials, or call SesV2Client.sendEmail with a configuration set name; either way, listen to the bounce topic and stop mailing those addresses."
---

| Java | AWS |
| --- | --- |
| `spring.mail.host` | `email-smtp.<region>.amazonaws.com` |
| `JavaMailSender.send` | `SesV2Client.sendEmail` |
| a bounce mailbox read by a job | an SNS topic from the configuration set |
