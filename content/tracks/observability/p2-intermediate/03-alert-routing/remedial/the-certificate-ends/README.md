# The Certificate Ends

Practice for *Alert Routing*. That kata sent alerts to people. Here you write the alerts themselves. A certificate that ends is the most unnecessary outage of all, because its date is known. Fill in `certificates.rules.yml`. A program looks at every website and gives you, with the label `instance`:

- `probe_ssl_earliest_cert_expiry`: the end of the certificate, in seconds since 1970;
- `probe_success`: 1 or 0.

| Alert | Fires when | Holds | `severity` |
| --- | --- | --- | --- |
| `CertificateEndsSoon` | less than 21 days are left, but at least 3 | 1h | `ticket` |
| `CertificateEndsNow` | less than 3 days are left, or it is over | 10m | `page` |
| `WebsiteNotChecked` | the check does not work, so nobody knows | 15m | `ticket` |

- Every alert has the label `team: web`.
- Never two alerts for one certificate: the ticket must be gone when the page comes. That is why it has a second border.
- The first two have a `summary` such as `shop.example: the certificate ends in 20d 0h 0m 0s`. So the value of the expression must be the **seconds** that are left: in a template, `humanizeDuration` does the rest, and `$labels.instance` is the name.
- The third one says `shop.example: the certificate is not checked`.
- Everybody who is woken up needs to know what to do: all three have a `runbook_url` that begins with `https://runbooks.example.com/`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
