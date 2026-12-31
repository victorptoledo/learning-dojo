# Event Signup

Practice for *Validate at the Boundary*. A web form sends signups as JSON. Write the zod schema in
`signup.ts` once, and let TypeScript infer the types.

Replace `z.object({})` in `SignupSchema`:

| Field | Rule |
| --- | --- |
| `name` | A string, trimmed, not empty after trimming |
| `email` | An email address (`z.email()`) |
| `seats` | A whole number from 1 to 4; `1` when it is missing |
| `diet` | Optional: `"none"`, `"vegetarian"` or `"vegan"` |

Unknown fields are dropped. `Signup` (what you get) and `SignupInput` (what you may send) are
already derived with `z.infer` and `z.input`: `seats` is optional only in the input.

Then write two functions:

| Function | Returns |
| --- | --- |
| `parseSignup(body: string)` | `{ ok: true, signup }`, or `{ ok: false, problems }`. A body that is not JSON gives `["body: not JSON"]`. Otherwise there is one `"path: message"` for **every** issue, with the path joined by dots and `"body"` for an empty path |
| `TicketCodeSchema` and `parseCode(text)` | The schema accepts `T-` and exactly 6 digits, and is **branded** `"TicketCode"`. `parseCode` gives the branded code, or `null` |

Never let an exception out: use `safeParse`, and wrap `JSON.parse` in `try`/`catch`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
