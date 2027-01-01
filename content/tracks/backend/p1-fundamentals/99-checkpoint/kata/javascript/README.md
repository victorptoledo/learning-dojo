# Checkpoint 1: Issue Tracker (TypeScript)

Projects (`DOJO`) hold issues numbered from 1 inside each project (`DOJO-1`, `DOJO-2`). The
types, the functions that validate the requests and the errors are in `issues.ts`,
`problems.ts` turns the errors into problem details, and `http.ts` is a small router. You write
`Tracker` (the rules, with everything in memory) in `tracker.ts`, and `createApi` in `api.ts`.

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
  blank), `status` (a known status), `assignee` (`null` clears it). Any other field is
  `BadRequest` (400).
- **Optimistic concurrency:** no `If-Match` → `IfMatchRequired` (**428**); an `If-Match` that
  is not the current version → `StaleIssue` (**412**); nothing changes in either case.
- Unknown projects and issues are `404`.
- Requests run at the same time. JavaScript runs one function at a time, so "find the next
  number, store the issue" and "check the version, store the change" are safe as long as
  nothing in between is an `await`: of two patches with the same `If-Match`, exactly one wins.

> Tip: `parsePatch` gives the fields of the body: `"assignee" in patch` tells a field that is
> `null` from one that is not there. `url.searchParams.get(name)` is `null` when the parameter
> is not there, and `isStatus` checks a status.
