---
from: javascript
status: draft
concept: "Objectives beyond the simple case"
from_way: "Lighthouse says 96 on your laptop."
native_way: "75% of real page loads show the main content in 2.5 s: a share under a threshold, from real users."
sensei_tip: "Core Web Vitals are latency objectives already. They use the share under a limit and not the average, for the same reasons."
---

| JavaScript world | SLOs |
| --- | --- |
| Core Web Vitals | latency SLI from users |
| Promise.allSettled | soft dependencies |
| error boundary | degrade and not fail |
| cron on a platform | freshness SLI |
