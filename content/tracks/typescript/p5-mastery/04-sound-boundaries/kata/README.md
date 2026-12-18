# Sound Boundaries

`@dojo/sound` compiles and its tests pass on a happy path, but its types promise more than the
code delivers: places where TypeScript's known holes (the *Soundness, Variance and Performance*
lesson) let a wrong program type-check. Close them. The hidden tests are of two kinds: runtime
tests with `node:test`, and **type-level tests** in which a line marked `@ts-expect-error` must
really be an error and an `Expect<Equal<A, B>>` must hold.

## 1. Variance: `Source<T>` and `Sink<T>`

- A `Source<Dog>` may be used as a `Source<Animal>`, never the reverse (covariant).
- A `Sink<Animal>` may be used as a `Sink<Dog>`, never the reverse (contravariant). Today a
  `Sink<Dog>` is accepted where a `Sink<Animal>` is expected: **method syntax** checks its
  parameters both ways. Make the compiler see the right variance (an `in`/`out` annotation, the
  property form of the member, or both).
- `fromArray` accepts a `readonly T[]`; `collect<T>()` returns a sink whose `items` is a
  `readonly T[]` (a caller cannot push into it behind the sink's back).

## 2. `unknown` at the boundary: `parseJson` and `isArrayOf`

- `parseJson(text, guard)` **requires** the guard and returns `T` only after `guard(value)`
  accepted the parsed value. Text that is not JSON throws `TypeError("invalid JSON")`; a value
  the guard rejects throws `TypeError("unexpected shape")`. No `as` cast should be needed.
- `isArrayOf(element)` returns a guard that checks **every** element (an empty array passes;
  an object with a `length` does not).

## 3. Exhaustiveness: `area` and `assertNever`

- `assertNever(value: never): never` only compiles where every case was handled, and throws
  `Error("unexpected value: " + JSON.stringify(value))` when data from outside breaks the
  promise at run time.
- `area` handles `circle`, `square` and `rect`, and calls `assertNever` for anything else, so
  adding a fourth kind to `Shape` without handling it would not compile.

## 4. Index access: `at(items, index)`

Returns the element at `index` (a negative index counts from the end) or `undefined`, and its
type says so: `T | undefined`. A fractional or out-of-range index gives `undefined`.

There are 2 tests in `tests/visible.test.ts` and 15 hidden ones (8 type-level sections).
