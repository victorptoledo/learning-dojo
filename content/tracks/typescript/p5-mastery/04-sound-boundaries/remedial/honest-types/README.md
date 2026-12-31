# Honest Types

Practice for *Sound Boundaries*. `src/index.ts` compiles and works on good input, but each of its
four parts lets a wrong program type-check. Close the holes. In the hidden type-level tests, a
line after `// @ts-expect-error` **must** be an error.

1. **`Formatter<T>`**. A `Formatter<Dog>` must not be accepted where a `Formatter<Animal>` is
   expected: it would be given cats. Method syntax checks parameters both ways; write the member
   as a **property** with a function type. The other direction must keep working.
2. **`readNumbers(json)`** returns `JSON.parse(json) as number[]`, whatever the text holds. Check
   the value and throw `TypeError("not a list of numbers")` unless it is an array whose **every**
   element is a number. Text that is not JSON throws the same error. No `as`.
3. **`lastOf(items)`** says `T` and returns `undefined` for an empty list. Make the type say so.
4. **`total(items)`** takes `number[]`, so callers with a `readonly` list cannot use it, and it
   sorts the caller's array as a side effect. Accept `readonly number[]` and leave the argument
   alone. `biggest` must still be right.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
