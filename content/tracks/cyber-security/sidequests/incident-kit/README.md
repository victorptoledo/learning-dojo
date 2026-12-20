# Sidequest: Incident kit

Security leadership is mostly method: decide what to fix first, look for the attacker in your
own logs, meet the legal deadlines, answer the people who report problems to you, and show
whether risk is going down. The Mastery checkpoint built the post-incident review (threats,
custody, one timeline, a remediation plan). Here you build the rest of the kit as code in
`incident.py`, in five stages:

1. **Vulnerability triage:** priority from known exploitation (KEV), the chance of exploitation
   (EPSS), reachability, exposure and the asset, with deadlines and exceptions that expire.
2. **IOC sweep:** indicators of compromise loaded from a shared list (defanged, commented) and
   searched for in DNS, network, proxy and file artifacts.
3. **Notification:** the clocks a breach starts, GDPR's 72 hours and LGPD's three working days,
   from the moment you became aware.
4. **Disclosure:** a `security.txt` checked against RFC 9116, and an intake for outside reports
   with deduplication, acknowledgement deadlines and coordinated disclosure dates.
5. **Metrics:** control coverage, open KEV exposure, NIST CSF gaps and month-over-month trends in
   plain words.

How it is checked: pytest imports `incident` and calls what each stage README names, with plain
dicts, lists and dates; `ruff` checks the style. Run `uv run pytest` locally.

When you are done, `[A]` copies a review prompt: give an AI your triage rules and ask which real
vulnerability of the last two years they would have ranked too low, and why.
