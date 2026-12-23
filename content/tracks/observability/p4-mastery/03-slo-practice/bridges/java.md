---
from: java
status: draft
concept: "Objectives beyond the simple case"
from_way: "A Resilience4j circuit breaker with failureRateThreshold and minimumNumberOfCalls."
native_way: "The same two numbers, over days and for users: an objective, and a minimum of events."
sensei_tip: "You already know why minimumNumberOfCalls exists: one failure out of one is not 100%. Alerts need it as well."
---

| Java world | SLOs |
| --- | --- |
| minimumNumberOfCalls | minimum events in the alert |
| fallbackMethod | soft dependency |
| @Scheduled job | freshness and coverage |
| SLA in a contract | looser than the SLO |
