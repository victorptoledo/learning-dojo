Write `Container`: a dependency-injection container small enough to read in one go.

| Member | Does |
| --- | --- |
| `register(type, factory, scope)` | `factory` builds the type, getting its dependencies from the container it receives; a type registered twice is an `IllegalStateException` |
| `get(type)` | an instance: `SINGLETON` builds it on first use and then returns the same one, `TRANSIENT` builds a new one each time |
| `created` | how many instances factories have built |

**Errors** are `IllegalStateException`s that help whoever wired it wrong:

- an unregistered type: `no registration for Clock`, plus ` (needed by Desk -> LoanRules)` when
  it was needed while building others (the chain of types being built, outermost first);
- a cycle: `cycle: Chicken -> Egg -> Chicken`.

Use `getSimpleName()` for type names, and keep the chain right even when a factory throws.
