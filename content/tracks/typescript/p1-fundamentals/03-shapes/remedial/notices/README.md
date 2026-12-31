# Notices

Practice for *Shapes*. `notices.ts` defines `Notice`, a **discriminated union** of the messages an
app can send. Write three functions.

| Function | Returns |
| --- | --- |
| `preview(notice)` | `"Email to ada@dojo.dev: Hello"`, `"SMS to +351 900: Hi"` or `"Push: Hi (3)"` (the badge in brackets) |
| `costInCents(notice)` | An email costs 1, a push 0, and an SMS 5 for **each started block of 160 characters** of its text (at least one block) |
| `parseNotice(input: unknown)` | A `Notice`, or `null` when the input is not a valid one |

End each `switch` with `default: return assertNever(notice);`, so that a new kind of notice stops
the code from compiling until every switch handles it.

`parseNotice` accepts a plain object (not `null`, not an array) with a known `kind`. The text
fields must be strings that are not empty, and `badge` a whole number of at least 0. The result
keeps only the fields of its kind.

```ts
parseNotice({ kind: "push", text: "Hi", badge: 3, color: "red" }); // { kind: "push", text: "Hi", badge: 3 }
parseNotice({ kind: "sms", text: "Hi" });                          // null: "phone" is missing
```

Do not use `any` or `as`: narrow with `typeof`, `Array.isArray`, `Number.isInteger` and a type
predicate (`value is Record<string, unknown>`).

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
