Write the constructor, `service`, `services` and `dataFindings` of `Split(modules, serviceOf)`.
`serviceOf` maps each module name to the service it would move to.

**The constructor** refuses, with an `IllegalArgumentException`: two modules with the same name
(`duplicate module NAME`), a module with no service (`module NAME has no service`), and a name in
`serviceOf` that is not a module (`unknown module NAME`).

`service(module)` is its service (`unknown module NAME` otherwise); `services()` is the set of
services, sorted by name.

**`dataFindings() -> List<String>`**: a table's owners are the services of the modules that
write it.

| Finding | When |
|---|---|
| `shared write: TABLE written by A, B` | more than one service writes the table (services sorted): the split needs a distributed transaction or a new owner |
| `cross read: S reads TABLE owned by O` | a module of service `S` reads a table that only `O` writes, `O` being another service: that read becomes an API call |
| `orphan table: TABLE` | a module reads a table no module writes |

The shared writes come first, by table; then the other findings in alphabetical order, each
once. A table with shared writers gives no cross reads (its owner is the problem).

> [!TIP]
> Build a `TreeMap` from table to the `TreeSet` of its writing services first: every finding is
> then a question about that map.
