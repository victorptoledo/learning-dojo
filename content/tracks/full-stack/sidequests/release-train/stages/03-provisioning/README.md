Add `plan(desired, actual)`, the heart of infrastructure as code: what to do to turn the
infrastructure that exists into the one described.

A `Resource` has an `id`, a `type`, `props`, optional `dependsOn` ids and `protected`.
`IMMUTABLE` lists, per type, the properties that cannot change in place.

1. A desired resource that depends on an id not desired is an `Error` (`a depends on unknown
   b`), and so is a cycle (`dependency cycle: a -> b -> a`).
2. Visit the desired resources in **dependency order**: by id, each one's dependencies (sorted)
   first. For each: not there yet, `+ create <id>`; another type, `-/+ replace <id> (type: old
   -> new)`; a change to an immutable property, `-/+ replace <id> (<the immutable changes>)`;
   other changes, `~ update <id> (<all changes>)`; none, nothing.
3. Then delete what is no longer desired, in **reverse** dependency order (dependents first):
   `- delete <id>`.

A change reads `key: old -> new` with `(none)` for a missing value; several are sorted by key
and joined with `, `. A protected resource that would be replaced or deleted is an `Error`
(`db is protected and would be replaced`) and nothing is planned.
