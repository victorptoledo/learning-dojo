Find the vulnerable components of a build from its SBOM.

| Name | Does |
| --- | --- |
| `parse_version(text)` | a key that sorts like Semantic Versioning: `MAJOR.MINOR.PATCH`, an optional `v`, an optional `-pre.release` (before the release: numeric identifiers compare as numbers and come before alphanumeric ones, which compare as text; more identifiers sort later when the others are equal), and `+build` metadata ignored; anything else is a `ValueError` |
| `in_range(version, spec)` | `spec` is comparisons (`>=`, `<=`, `>`, `<`, `==`) joined by `,` (all must hold), and alternatives of those joined by `\|\|` (any may hold) |
| `parse_purl(purl)` | `(ecosystem, name, version)` from `pkg:<ecosystem>/<name>@<version>`, qualifiers after `?` dropped, `%40` decoded to `@`; not starting with `pkg:` is a `ValueError` |
| `scan(sbom, advisories)` | the findings |
| `summary(findings)` | `{"critical", "high", "medium", "low"}` counts, all four present |

An SBOM is `{"components": [{"purl": ...}, ...]}`. An advisory is `{"id", "ecosystem",
"package", "affected", "severity", "fixed"?}`. A component is affected by an advisory with the
same ecosystem, the same package name (for `pypi`, names compare lower case with runs of `-`,
`_` and `.` as one `-`, as PEP 503 says) and a version in `affected`.

A finding is `{"component", "version", "advisory", "severity", "fixed"}` (`fixed` is `None` when
the advisory has none), sorted by severity (critical first), then component name, then
advisory id.
