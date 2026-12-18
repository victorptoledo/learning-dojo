People outside find your bugs. Make it easy to tell you, and answer well.

**`parse_security_txt(text, now)`** reads a `security.txt` (RFC 9116) and returns
`(fields, problems)`:

- `fields` maps the known field names, in lower case, to the list of their values. The known
  names are in `SECURITY_TXT_FIELDS`. Unknown fields are ignored, as the RFC allows.
- Blank lines and `#` comments are skipped, and field names are case-insensitive.

The problems come in this order:

| Problem | When |
| --- | --- |
| `line 5: not a field` | a line without `Name: value` (a name with a space is not a name) |
| `expires appears 2 times` | a field from `ONCE` repeated, in name order |
| `no contact` | no `Contact` at all |
| `contact must be a mailto:, https:// or tel: URI: security@example.com` | for each bad contact |
| `policy must use https: http://...` | for any `http://` value of a field in `WEB`, in name order |
| `expires is required` | no `Expires` at all |
| `expires is not a date: ...` | the first `Expires` does not parse as an ISO date and time |
| `expires needs a time zone` | it parses, but without a time zone |
| `expires is in the past` | it is before `now` |
| `expires is more than a year away` | it is more than 366 days after `now` |

**`publication_date(reported, fix_released=None, embargo_days=90, after_fix_days=30)`** gives the
date to publish:

- `after_fix_days` after the fix is released;
- but never later than `embargo_days` after the report;
- without a fix, `embargo_days` after the report.

**`business_days_after(start, days)`** is the date `days` business days after `start`.

**`Intake`** keeps one case per problem:

- `receive(report, on)` takes a report, `{"reporter", "asset", "kind", "location"}`.
  - The same problem is the same asset and kind (any case) and the same location. Locations
    are compared in lower case, without query, fragment or trailing `/`.
  - The result is `("new", "VR-001")`, numbered in order, or `("duplicate", id)`.
  - A duplicate adds its reporter to the case's `reporters`, once.
- `acknowledge(id, on)` records the acknowledgement.
- `late_acknowledgements(today)` lists, sorted, the cases acknowledged after `ACK_DAYS` (3)
  business days, or not acknowledged yet when today is past that.
- `credit(id)` names the first reporter.

> [!TIP]
> Duplicates are normal: a popular bug arrives from five people in a week. Credit the first, and
> thank the rest.
