# Typed Lookup

Practice for *Typed Collections*. `lookup.ts` has four helpers. For each one, write the **body**
and replace the loose **signature** (`unknown`, `string`) with a generic one that keeps the
caller's types.

| Function | Returns | The precise type |
| --- | --- | --- |
| `prop(item, key)` | `item[key]` | Only keys of the item are accepted, and `prop(user, "age")` is `number` |
| `compact(items)` | The items that are neither `null` nor `undefined`, in order (`0`, `""` and `false` stay) | An array of `string \| null` gives `string[]` |
| `groupBy(items, keyOf)` | A `Map` from each key to its items, both in the order they appear | `groupBy(users, u => u.age)` is `Map<number, User[]>` |
| `findFirst(items, test)` | The first item that passes, or `undefined` | With a type guard `(p): p is Cat` it is `Cat \| undefined`; with a plain test, `T \| undefined` |

`findFirst` needs two **overload signatures**, the type-guard one first, above one
implementation. For `prop`, use two type parameters: `T` and `K extends keyof T`.

The type-level tests are in `tests/*.types.ts`: each `// test:` section passes when `tsc` finds
no error in it. A line after `// @ts-expect-error` **must** be an error.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
