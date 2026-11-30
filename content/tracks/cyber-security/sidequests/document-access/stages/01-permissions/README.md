Write `can(user, action, document) -> Decision`. Actions are `read`, `comment`, `edit`, `share`
and `delete`; any other action is a `ValueError` (a bug in the caller, not a denial).

| Role in `document.shares` | Allows |
|---|---|
| `viewer` | `read` |
| `commenter` | `read`, `comment` |
| `editor` | `read`, `comment`, `edit` |

Decide in this order, and return the **first** answer that applies:

| Check | Decision |
|---|---|
| the user is in another organisation (`user.org != document.org`), whoever they are | denied, `other organisation` |
| the document is deleted | only the owner may `read` it (allowed, `owner`); anything else is denied, `document deleted` |
| the user is the owner | allowed, `owner` |
| the user's share role allows the action | allowed, `shared as ROLE` |
| the user is an admin of the organisation and the action is `read` or `delete` | allowed, `org admin` |
| the user has a share role | denied, `role ROLE cannot ACTION` |
| the user is an admin | denied, `admins cannot ACTION` |
| otherwise | denied, `not shared` |

Deny by default: nothing is allowed unless a row above allows it. A user id alone proves
nothing: an `ana` of another organisation is not the owner `ana`.

> [!TIP]
> Write the denials as early returns and the grants as a short list; the reason strings then
> fall out of the structure.
