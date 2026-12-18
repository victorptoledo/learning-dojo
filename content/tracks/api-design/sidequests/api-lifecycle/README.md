# Sidequest: API lifecycle

Designing an API is the first week; the next years are spent changing it without breaking
anyone, retiring what is no longer wanted, and keeping it up. You build the tooling an API
platform team relies on, in package `dojo.lifecycle`, in five stages:

1. **Diff:** compare two descriptions of an API and classify every change as breaking or not.
2. **Release:** the semantic version and the changelog that follow from a diff.
3. **Deprecation:** announce with standard headers, run brownouts, answer 410 at the sunset,
   and know which clients still call.
4. **Burn rate:** multi-window alerts on an SLO's error budget, as in the Google SRE workbook.
5. **Resilience:** a circuit breaker for failing dependencies and load shedding by priority.

`Field`, `Operation`, `Change` and `Response` are given in the starter. How it is checked: JUnit
tests call what each stage README names; times are passed in. Build locally with `mvn test`.

When you are done, `[A]` copies a review prompt: give an AI your diff rules and ask which real
changes they miss (enum values, defaults, a field whose meaning changed) and how a contract test
suite would catch them.
