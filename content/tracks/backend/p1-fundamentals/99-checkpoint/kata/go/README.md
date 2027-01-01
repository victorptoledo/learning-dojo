# Checkpoint 1: Issue Tracker (Go)

Projects (`DOJO`) hold issues numbered from 1 inside each project (`DOJO-1`, `DOJO-2`). The
types, which validate the requests, and the errors are in `issues.go`, and `respond.go` reads
and writes JSON and problem details. You write `Tracker` (the rules, with everything in memory)
in `tracker.go`, and `NewHandler` in `api.go`.

An issue starts at version 0, and every change adds one. The version in quotes is the issue's
**ETag** (`"0"`, `"1"`, ...).

## Endpoints

| Request | Answer |
| --- | --- |
| `POST /projects` `{"key": "DOJO", "name": "..."}` (validated) | `201` and the project; duplicate key `409` |
| `POST /projects/{key}/issues` `{"title", "assignee"?}` (validated) | `201`, `Location: /projects/{key}/issues/{number}`, `ETag`, the issue |
| `GET /projects/{key}/issues/{number}` | `200`, the issue, `ETag` |
| `GET /projects/{key}/issues?status=&assignee=&page=0&size=20` | `200`, an `IssuePage` sorted by number |
| `PATCH /projects/{key}/issues/{number}` with `If-Match` and a merge-patch body | `200`, the issue and its new `ETag` |

## Rules

- The next issue number is the project's highest number plus one. A blank assignee is no
  assignee.
- Filters are optional and combine; `status` must be a known status. `page` is 0 or more and
  `size` 1 to 50. Anything else is `400`.
- `PATCH` (`application/merge-patch+json`) changes only the fields present: `title` (not
  blank), `status` (a known status), `assignee` (`nil` clears it). Any other field is
  `badRequest` (400).
- **Optimistic concurrency:** no `If-Match` → `errIfMatchRequired` (**428**); an `If-Match`
  that is not the current version → `staleIssue` (**412**); nothing changes in either case.
- Unknown projects and issues are `404`.
- Requests run at the same time. Every request runs in its own goroutine, so the steps "find
  the next number, store the issue" and "check the version, store the change" each need the
  mutex: of two patches with the same `If-Match`, exactly one wins.

> Tip: decode the patch into a `map[string]any`: a field that is JSON `nil` is there, with the
> value `nil`. A nil `*int` can mean "no `If-Match`". `Status.Valid` checks a status.
