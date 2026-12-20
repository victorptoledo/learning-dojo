---
from: javascript
status: draft
concept: "DNS and email for a service"
from_way: "Nodemailer with SMTP, and DNS in Vercel's or Cloudflare's panel."
native_way: "@aws-sdk/client-sesv2 (or Nodemailer's SES transport), and Route 53 records in the stack."
sensei_tip: "Nodemailer accepts an SES transport built from SESv2Client; pass the configuration set in the message headers so bounces reach your topic."
---

| Node.js | AWS |
| --- | --- |
| `nodemailer.createTransport(smtp)` | SES transport or `SendEmailCommand` |
| `dns.promises.resolveTxt` | check SPF and DMARC records |
| a webhook from the mail provider | SNS or EventBridge events from SES |
