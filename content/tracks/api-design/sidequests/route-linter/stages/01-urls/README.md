## The routes file

One route per line: `METHOD /path STATUS...`, for example `GET /products/{productId} 200 404`.
Methods are `GET`, `POST`, `PUT`, `PATCH` and `DELETE`; statuses are three digits from `100`
to `599`, at least one. Everything after `#` is a comment; blank lines are skipped. Path
segments are literals (`products`) or parameters in braces (`{productId}`).

## `ApiLinter.lint(spec)`

Returns every finding, by line, and within a line in the order of the table. A line that is
not a route gives only a `syntax` finding. `Finding.toString()` (given) prints
`line N: rule: message`.

| Rule | Message (exactly) | When |
|---|---|---|
| `syntax` | `expected 'METHOD /path STATUS...'` | anything else |
| `trailing-slash` | `the path ends with /` | a path longer than `/` that ends with `/` |
| `file-extension` | `segment 'S' has a file extension` | a literal with a `.` (then it gets no `kebab-case` finding) |
| `kebab-case` | `segment 'S' is not kebab-case` | a literal that is not lowercase letters and digits joined by single `-` |
| `no-verbs` | `segment 'S' is a verb: name the resource, let the method be the verb` | the first word of a literal (split at `-` and before capitals: `getProducts` → `get`) is one of `get create update delete remove add fetch list set make do` |
| `plural-collections` | `'S' holds items: use a plural noun` | a literal followed by a parameter that does not end in `s` |
| `param-name` | `parameter '{S}' is not lowerCamelCase` | a parameter name that is not `[a-z][a-zA-Z0-9]*` |
| `nesting` | `nested deeper than two levels: link to the inner resource instead` | more than two parameters |
| `duplicate-route` | `METHOD /path/{} is already defined on line M` | the same method and path again, parameters compared as `{}` |

The segment rules (`file-extension` to `param-name`) go segment by segment, left to right;
for one literal, in the order of the table. `nesting` and `duplicate-route` come after them.

> [!TIP]
> Parse a line into a small record (method, segments, statuses) first; every rule is then a
> few lines over that record.
