A monorepo stays fast only if CI builds and tests what a change can break, not everything. Add
the affected-only build and the boundaries that keep packages apart. A `Workspace` has a
`name`, the `dir` it lives in, `tags` (`type:app`, `scope:shop`) and `dependsOn`, the names of
the workspaces it imports.

| Function | Returns |
| --- | --- |
| `owner(workspaces, file)` | the workspace whose `dir` holds the file (`dir` then `/`), the longest `dir` when folders nest; `null` for none |
| `buildOrder(workspaces)` | every workspace name, dependencies before dependents |
| `affected(workspaces, changed, global)` | the workspaces to rebuild for the changed files, in build order |
| `checkBoundaries(workspaces, rules)` | the dependencies the rules forbid, sorted |

**Build order.** Visit the workspaces by name in alphabetical order, and each one's
dependencies in alphabetical order before it. Ignore dependencies on names that are not
workspaces. A cycle is an `Error`: `dependency cycle: a -> b -> c -> a`, from the first name of
the cycle reached back to itself.

**Affected.** A changed file in `global` (the lock file, the base `tsconfig`) affects every
workspace. Otherwise each file's owner is affected, along with every workspace that depends on
an affected one, directly or not. A file no workspace owns (docs) affects nothing.

**Boundaries.** A `BoundaryRule` `{ from, allow }` says that a workspace with tag `from` may
depend only on workspaces with at least one tag in `allow`. Check every dependency against
every rule:

- a dependency outside the workspace gives `@shop/contracts depends on zod-shapes, which is
  not in the workspace`;
- a broken rule gives `@shop/ui (type:ui) may not depend on @shop/web (type:app, scope:shop)`,
  with the target's tags in their order.

> [!NOTE]
> Nx, Turborepo and Bazel compute the same graph. The boundaries matter as much as the speed:
> without them a monorepo turns into one big ball of mud where a shared package imports an app.
