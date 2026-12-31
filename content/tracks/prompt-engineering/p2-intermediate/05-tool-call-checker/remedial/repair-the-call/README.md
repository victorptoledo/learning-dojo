# Repair the Call

Practice for *Tool Call Checker*. When a call is wrong, you tell the model, and it tries again: two more seconds and more money. But many mistakes are harmless, and the right value is **obvious**. Repair these yourself, write it down, and send only the real mistakes back. Write `repair.py`.

**`repair(arguments, schema) -> Repaired`** with `arguments` (a new dictionary), `notes` and `problems`, all in the order of `properties`. The schema is an object schema with `properties` and `required`.

First the **names**. For a property that is missing, look for an unknown argument with the same letters, when you ignore case, `_`, `-` and spaces: `userId` for `user_id`. Only when there is exactly **one**. Note: `userId → user_id`.

Then the **value**, by its `type`:

| Type | Repair | Note |
| --- | --- | --- |
| `integer` | a text with a whole number (`" 5 "`, `"-7"`, `"1,000"`), or a float without a rest (`5.0`) | `count: '5' → 5` |
| `number` | a text with a number, like above and with a point | `price: '2.50' → 2.5` |
| `boolean` | the texts `true`, `yes`, `false`, `no`, in any case | `fast: 'Yes' → True` |
| `string` | a number, but never a boolean | `zip: 1234 → '1234'` |
| `string` with `enum` | a text that is the same as exactly one of the values without case and spaces at the ends | `unit: 'KM' → 'km'` |
| `array` | one value alone becomes a list, when it is of the type of the `items` (a text, a number, …) | `tags: 'a' → ['a']` |

The values in the notes are written with `repr`. A `null` for a property that is not `required` is left out, with the note `limit: left out null`.

What is left is a problem: `count: expected integer, got 'five'`, `unit: expected one of km, mi, got 'cm'`, `city: missing`, and at the end, sorted, `foo: unknown argument`. A value with a problem stays as it is, and an unknown argument stays too.

Do not guess: `"5 or 6"`, `5.5` for an integer and `"maybe"` are real mistakes. And never repair a **destructive** tool: with `repair(arguments, schema, strict=True)` the same things are found, but each note becomes a problem `not repaired: count: '5' → 5`, and the arguments stay as they were.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
