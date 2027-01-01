# Access Check (TypeScript)

Three small pieces of an authorization service, one per idea from the lesson. You write `Rbac`
in `rbac.ts`, `RelationGraph` in `relationGraph.ts` and `redact` in `pii.ts`; `PiiKind` is
given.

## 1. `new Rbac(permissionsByRole, inherits)`: roles with inheritance

- A role has its own permissions plus every permission of the roles it **inherits**,
  transitively (`admin` → `editor` → `viewer`).
- A permission `type:*` (such as `documents:*`) grants every permission of that type
  (`documents:read`, `documents:delete`), and nothing of other types.
- `allows(roles, permission)` is true when **any** of the roles grants it; unknown roles grant
  nothing.
- An inheritance **cycle** is a `RangeError` in the constructor. A role that is reached by two
  paths is not a cycle.

## 2. `RelationGraph`: relationship-based access

`write(object, relation, subject)` and `delete(...)` store tuples like
`document:roadmap#owner@user:ana`. A subject is a user (`user:ana`) or a **userset**
(`group:eng#member`: everyone who has `member` on `group:eng`).

`check(object, relation, user)` follows this schema:

- `owner`, `parent` and `member`: only the stored tuples (and usersets in them).
- `editor` = direct editors ∪ owners.
- `viewer` = direct viewers ∪ editors ∪ **viewers of each `parent`** of the object (folders
  nest).

Data may contain cycles (two folders that are each other's parent, two groups that contain each
other): the check must still terminate.

## 3. `redact(record, classification, scopes)`

Returns a **new** object with the record's fields in the same order; never changes the input.

- With the scope `pii:read`, everything is returned as is.
- Otherwise, fields classified as:
  - `EMAIL`: first character + `***` + everything from the `@` (`a***@example.com`); without a
    usable `@`, `***`;
  - `PHONE`: `***` + the last 4 digits (`***4321`); fewer than 4 digits, `***`;
  - `NAME`: the first letter and a dot (`A.`);
  - `SECRET`: the field is **removed**.
- Unclassified fields and `null` values are copied as they are.
