# Sidequest: API lifecycle

Designing an API is the first week; the next years are spent changing it without breaking
anyone, knowing who owns and uses what, and keeping it up. The breaking-change diff and the
deprecation headers were the Intermediate checkpoint. You build the rest of the tooling an API
platform team relies on, in package `dojo.lifecycle`, in five stages:

1. **Catalogue:** a scorecard of owners, contracts and maturity, and the time new consumers
   take to a first successful call.
2. **Release:** the semantic version and the changelog that follow from a diff's changes.
3. **Query cost:** refuse unbounded pages, unindexed filters and expensive expansions, with
   problem details.
4. **Burn rate:** multi-window alerts on an SLO's error budget, as in the Google SRE workbook.
5. **Resilience:** a circuit breaker for failing dependencies and load shedding by priority.

`Change` and `Response` are given in the starter. How it is checked: JUnit
tests call what each stage README names; times are passed in. Build locally with `mvn test`.

When you are done, `[A]` copies a review prompt: give an AI your scorecard rules and query
limits and ask which real incidents they would not have prevented, and what to measure next.
