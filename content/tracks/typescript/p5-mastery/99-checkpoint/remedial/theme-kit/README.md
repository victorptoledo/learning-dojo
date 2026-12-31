# Theme Kit

Practice for *Checkpoint 5*. Finish **`@dojo/flags`**, here a tiny library where an app declares
the options of its theme:

```ts
const theme = defineTheme({ color: ["blue", "red"], density: ["cozy", "compact"] });
const client = createTheme(theme);
client.get("color");                       // "blue" | "red"; the first choice is the default
await client.load(() => fetch(...));       // applies { "color": "red" }
```

The tests import the package **by its name**.

**`package.json`**: `exports` also offers `"./*"`, which opens every internal file. Leave only `"."`
and `"./package.json"`.

**`src/index.ts`**

| Export | Does |
| --- | --- |
| `defineTheme(options)` | Returns its argument and keeps every literal type, with a `const` type parameter. An option with no choices throws a `RangeError` |
| `Choice<T, K>` | The union of the choices of option `K`: `"blue" \| "red"` |
| `parseChoices(theme, input: unknown)` | The choices in the input, or `null` when it is not valid. Build a **zod** object from the theme: every option optional, each one of its choices, and **no other keys** (`z.strictObject`) |
| `createTheme(theme)` | A client with the two methods below |

| Method | Does |
| --- | --- |
| `get(key)` | The loaded choice, or the first choice of the option |
| `load(fetchChoices)` | Awaits `fetchChoices()` and applies its result. The result **replaces** what was loaded before. Returns `"applied"`, or `"invalid"` when `parseChoices` refuses it, or `"stale"` when another `load` **started** after this one; the last two change nothing. When `fetchChoices` rejects, `load` rejects with the same error |

For `"stale"`, count the loads: remember your number before the `await` and compare it after.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
