# Domain and Mail

The shop bought `shop.example.com` and runs in two regions: the website is a CloudFront
distribution, the API an Application Load Balancer in `eu-west-1` with a standby in
`us-east-1`, and the database an RDS instance in a VPC. Nothing has a name yet, and the
order confirmations go out from a test address. Write `dns-mail.yaml`, a CloudFormation
template, so the domain points at all of it and the shop can send email that arrives.

The parameters are given (their defaults are the shop's values). The starter already has
the public hosted zone.

**DNS**

| What | How |
| --- | --- |
| Private zone | `internal.<domain>`, attached to the `VpcId` parameter in the stack's region. |
| Apex | `A` and `AAAA` alias records for `<domain>` to `DistributionDomainName`, in CloudFront's hosted zone `Z2FDTNDATAQYW2`. |
| `www` | A `CNAME` to `<domain>`, TTL 300. |
| Health check | `HTTPS` on `PrimaryAlbDnsName`, path `/health`, failing after at most 3 checks. |
| `api` | Two failover `A` alias records: `PRIMARY` to the primary ALB with the health check, `SECONDARY` to the standby ALB; both evaluate the target's health. Each ALB's hosted zone is a parameter. |
| Database | `db.internal.<domain>`, a `CNAME` to `DatabaseEndpoint` in the private zone, TTL 60 or less. |
| Output | `NameServers`: the public zone's name servers joined with commas, for the registrar. |

Every record goes in its zone with `HostedZoneId: !Ref ...`; there must be one record per
name and type (two for `api`, one per failover role).

**Email with SES**

| What | How |
| --- | --- |
| Configuration set | Named `shop-transactional`: suppress addresses that bounced or complained, require TLS, turn on reputation metrics. |
| Events | Bounces and complaints (and rejects, if you like) of the configuration set go to an SNS topic. |
| Identity | The domain `<domain>` itself, with 2048-bit DKIM keys, `mail.<domain>` as its MAIL FROM domain (reject the message if its MX is missing), and the configuration set as default. |
| DKIM | The three `CNAME`s SES asks for: name `!GetAtt <Identity>.DkimDNSTokenName1` with value `!GetAtt <Identity>.DkimDNSTokenValue1`, and so on for 2 and 3. |
| MAIL FROM | On `mail.<domain>`: an `MX` `10 feedback-smtp.<region>.amazonses.com` and a `TXT` SPF record `"v=spf1 include:amazonses.com ~all"`. |
| DMARC | A `TXT` on `_dmarc.<domain>`: `v=DMARC1`, policy `quarantine` or `reject`, aggregate reports to `dmarc-reports@<domain>`. |
| Sender policy | One IAM managed policy: `ses:SendEmail` on the domain identity and on `configuration-set/shop-transactional`, only when `ses:FromAddress` is `no-reply@<domain>`. Nothing else. |

TXT values are written with their quotes inside the YAML string: `'"v=spf1 ..."'`.

The tests read the template as a deployed stack would (parameters filled in, `!Sub` and
`!Ref` resolved, account `111122223333`, region `eu-west-1`), run the sender policy through
the dojo's IAM evaluator, and cfn-lint checks the template. Nothing is deployed.

There are 29 tests: 1 in `tests/test_visible.py`, 27 hidden ones and the cfn-lint check.
