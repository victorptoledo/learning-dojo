# What Do They Need?

Practice for the *Final Exam*. You want to rename `userName` to `name` in your API. The tests are green, because they are **your** tests. But the app on the phones still reads `userName`. With a **consumer contract**, each reader of an API writes down what it needs, and the API checks this before every release. Write in `contract.ts`:

A `Need` says what one reader expects:

```ts
type Need = "string" | "number" | "boolean" | "any" | { list: Need } | { maybe: Need } | { fields: Record<string, Need> };
```

- `maybe`: the value can be missing (`undefined`) or `null`. When it is there, it must fit.
- `fields`: an object that has at least these fields. **Other fields never matter**: so an API can always add something.
- `any`: something must be there, `null` too, but not `undefined`.

**`check(need, value): string[]`** returns all problems, or an empty list. Each problem says where it is:

| Problem | Text |
| --- | --- |
| another type | `user.age: expected number, got string` |
| not there | `user.name: missing` |
| in a list | `songs[2].title: expected string, got null` |
| the value itself | `(root): expected list, got object` |

The names of the types are `string`, `number`, `boolean`, `null`, `list` and `object`. The problems are in the order of the need, and in a list by place. When an object or a list is not one, look no deeper.

**`canRelease(contracts, answers): Verdict`** checks a new version. A `Contract` has `reader`, `endpoint`, `need` and `live`: is this reader in use in production? `answers` has an example answer of the new version for each endpoint. The verdict is `{ ok, blocked, warnings }`, two lists of texts such as
`phone-app GET /me: user.name: missing`, in the order of the contracts. Problems of readers that are live go into `blocked`, the others into `warnings`. `ok` is true when nothing is blocked. An endpoint without an answer has the one problem `no such endpoint`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
