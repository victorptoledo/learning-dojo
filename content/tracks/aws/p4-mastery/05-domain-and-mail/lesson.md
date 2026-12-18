# Domain and Mail

The lesson covered Route 53 and SES. Here you give a two-region shop its names and its
email in one CloudFormation template: a public and a private hosted zone, alias records
for CloudFront, failover for the API driven by a health check, an internal name for the
database, a domain identity with DKIM, a MAIL FROM domain with SPF, DMARC, a configuration
set that suppresses bounces and reports them, and a policy that lets the API send as
`no-reply@` and nothing else. Press **Enter** to create the kata folder and open it.
