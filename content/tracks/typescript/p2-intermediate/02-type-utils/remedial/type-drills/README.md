# Type Drills

Practice for *Type Utilities*. There is **no runtime code**: replace each `unknown` in `drills.ts`
with a type. Each drill uses one tool.

| Type | Tool | Example |
| --- | --- | --- |
| `Nullable<T>` | mapped type | `Nullable<{ a: string }>` is `{ a: string \| null }` |
| `Prefixed<T, P>` | key remapping | `Prefixed<{ id: number }, "user_">` is `{ user_id: number }`, for string keys only |
| `MethodNames<T>` | mapped type plus `[keyof T]` | `MethodNames<{ run(): void; id: number }>` is `"run"` (`never` when there is none) |
| `FirstArg<F>` | `infer` | `FirstArg<(id: number, name: string) => void>` is `number`; `never` for a function without parameters and for anything that is not a function |
| `DeepPartial<T>` | recursion | Every property optional, through nested objects. Arrays and functions stay as they are |
| `TrimStart<S>` | template literal and recursion | `TrimStart<"  hi ">` is `"hi "` |

`Expect<Equal<A, B>>` checks that two types are identical. Run the checks with `npm test`, which
only runs `tsc`.

> [!TIP]
> To choose between keys, map each one to itself or to `never`, then read all the values at once:
> `{ [K in keyof T]: ... ? K : never }[keyof T]`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
