# DNS and Email: Route 53 and SES

Two things every production system needs and nobody plans for until launch week: names that
point at the right place, and email that lands in the inbox instead of the spam folder. On
AWS they are **Route 53** and **Simple Email Service (SES)**. This lesson covers both, with
the parts that go wrong in production. The high-availability lesson introduced Route 53's
routing policies; here you build the zones and records around them.

## DNS in one page

A name such as `api.shop.example.com` is resolved from right to left: the root servers
point at the `.com` servers, which point at the **name servers** of `example.com`'s zone,
which answer with the record. A **hosted zone** is that last step: the set of records for a
domain, served by four Route 53 name servers.

| Record | Holds | Example |
| --- | --- | --- |
| `A` / `AAAA` | IPv4 / IPv6 addresses | `203.0.113.10` |
| `CNAME` | another name (never at the apex) | `www` → `shop.example.com` |
| `MX` | mail servers with priorities | `10 inbound-smtp.eu-west-1.amazonaws.com` |
| `TXT` | text: SPF, DMARC, verification tokens | `"v=spf1 include:amazonses.com ~all"` |
| `NS`, `SOA` | the zone's name servers and its authority (created for you) | |
| `CAA` | which certificate authorities may issue for the domain | `0 issue "amazon.com"` |
| `SRV`, `PTR` | services and reverse lookups | |

The **TTL** says how long resolvers cache an answer. Long TTLs (hours) are cheap and fast;
short ones (60 s) let you change things quickly. Lower the TTL a day **before** a migration,
not during it.

## Hosted zones

- A **public hosted zone** answers the internet. Registering the domain with Route 53
  creates it; for a domain registered elsewhere, create the zone and set its four name
  servers (the `NameServers` attribute) at the registrar: this is **delegation**. A
  subdomain can be delegated the same way, with `NS` records in the parent zone pointing at
  a child zone, often in another account (`dev.shop.example.com` owned by the dev account).
- A **private hosted zone** is attached to one or more VPCs and answers only inside them:
  `db.internal.shop.example.com` for the database, so clients never hard-code an endpoint.
  Resolution needs `enableDnsSupport` and `enableDnsHostnames` on the VPC; **Route 53
  Resolver** endpoints forward names between VPCs and an on-premises network.
- The same name in a public and a private zone is **split-horizon DNS**: inside the VPC the
  private answer wins.
- Each zone costs a monthly fee; queries are charged per million, except alias queries to
  AWS resources.

## Alias records

The DNS standard forbids a `CNAME` at the apex (`shop.example.com` itself), yet the apex
must reach a CloudFront distribution or a load balancer whose IPs change. Route 53's
**alias** records solve it: an `A` or `AAAA` record whose `AliasTarget` is the AWS
resource's DNS name and **its** hosted zone id (CloudFront's is always `Z2FDTNDATAQYW2`, each
load balancer exposes `CanonicalHostedZoneID`). Route 53 answers with the target's current
addresses. Alias records have no TTL of their own, cost nothing to query, and with
`EvaluateTargetHealth` they follow the target's health.

```yaml
ApexRecord:
  Type: AWS::Route53::RecordSet
  Properties:
    HostedZoneId: !Ref PublicZone
    Name: shop.example.com
    Type: A
    AliasTarget:
      DNSName: !GetAtt Distribution.DomainName
      HostedZoneId: Z2FDTNDATAQYW2
```

## Health checks and failover

A **health check** probes an endpoint (HTTP, HTTPS or TCP, optionally matching a string)
from several regions every 10 or 30 seconds, and fails after a threshold of failures. It can
also watch a CloudWatch alarm, or combine other checks (calculated checks). **Failover**
records pair a `PRIMARY` with a health check and a `SECONDARY` that takes over when it
fails; weighted, latency and geolocation records use health checks the same way, skipping
unhealthy answers. Failover is only as fast as the TTL plus the detection time, so keep both
short on records that fail over, and test it in a game day.

## Certificates and DNS validation

ACM proves you own a domain with a `CNAME` it asks you to publish; with the zone in Route 53,
CloudFormation can create it for you (`DomainValidationOptions` with `HostedZoneId`), and
renewal is automatic as long as the record stays. A `CAA` record limiting issuance to
`amazon.com` blocks other authorities.

## Sending email with SES

SES sends transactional mail (receipts, password resets) and bulk mail through an API
(`SendEmail` in SES v2) or SMTP. A new account starts in the **sandbox**: it may send only to
verified addresses, at a low quota, until you request production access with a description
of how you handle bounces and complaints.

You send from a verified **identity**: an email address, or better the whole **domain**.
Three DNS records decide whether receivers trust it:

| Mechanism | Proves | Record |
| --- | --- | --- |
| **DKIM** | the message was signed by the domain and not altered | three `CNAME`s SES gives you (Easy DKIM, key length 2048 bits, rotated by SES) |
| **SPF** | the sending server may send for the envelope sender (MAIL FROM) | a `TXT` `v=spf1 include:amazonses.com ~all` on the MAIL FROM domain |
| **DMARC** | what receivers do when DKIM or SPF fail to align with the visible From, and where to report | a `TXT` on `_dmarc.<domain>`: `v=DMARC1; p=quarantine; rua=mailto:...` (policy `none`, `quarantine` or `reject`) |

By default the envelope sender is an `amazonses.com` address, so SPF aligns with SES's domain,
not yours. A **custom MAIL FROM domain** (`mail.shop.example.com`) needs an `MX` pointing at
`feedback-smtp.<region>.amazonses.com` and the SPF record, and makes SPF align too. Start
DMARC at `p=none` to collect reports, then move to `quarantine` and `reject`. Gmail and
Yahoo require SPF, DKIM and DMARC for bulk senders since 2024.

## Bounces, complaints and reputation

Receivers judge a sender by its **bounce** and **complaint** rates; SES pauses an account
whose bounce rate stays above about 10 % or complaint rate above about 0.5 %.

- A **configuration set** groups sending rules: event destinations (SNS, EventBridge,
  CloudWatch, Firehose) for sends, deliveries, bounces, complaints, opens and clicks; the
  **suppression list** that stops sending to addresses that bounced or complained;
  `TlsPolicy: REQUIRE`; reputation metrics; and dedicated IP pools.
- Process bounce and complaint events: mark the address undeliverable in your database and
  stop mailing it.
- Separate transactional and marketing mail (different configuration sets, or subdomains), so
  a campaign's complaints do not delay password resets.
- Restrict who may send: an IAM policy with `ses:SendEmail` on the identity and the condition
  `ses:FromAddress`, so a compromised service cannot send as `ceo@`.

Receiving is possible too (receipt rules that store mail in S3 or invoke Lambda, with an `MX`
to `inbound-smtp.<region>.amazonaws.com`), in the regions that support it.

## Summary

- A hosted zone holds a domain's records; delegate it with its name servers, and use private
  zones for internal names inside VPCs.
- Alias records reach CloudFront, load balancers and S3 at the apex, for free.
- Health checks and failover, weighted or latency records move traffic away from failures as
  fast as the TTL allows.
- SES sends from a verified domain; DKIM, SPF with a custom MAIL FROM, and DMARC make mail
  trusted.
- Configuration sets, event destinations and the suppression list keep bounce and complaint
  rates low, and `ses:FromAddress` limits who sends as whom.

## Further reading

- Amazon Route 53 Developer Guide, "Working with hosted zones": <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/hosted-zones-working-with.html>
- Route 53, "Choosing between alias and non-alias records": <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-choosing-alias-non-alias.html>
- Route 53, "Configuring DNS failover": <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-configuring.html>
- Amazon SES Developer Guide, "Authenticating email with DKIM, SPF and DMARC": <https://docs.aws.amazon.com/ses/latest/dg/email-authentication-methods.html>
- Amazon SES, "Using configuration sets" and "Suppression list": <https://docs.aws.amazon.com/ses/latest/dg/using-configuration-sets.html>
