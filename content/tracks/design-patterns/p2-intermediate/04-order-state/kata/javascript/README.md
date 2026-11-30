# Order State (TypeScript)

`Order` keeps its status in a string. Every method re-checks it with `===`, `describe()` is
an `if/else` ladder over the same strings, and the fields that only exist in one status (the
tracking number, the cancel reason, the refund) sit in the class whether they apply or not.
A typo in a status is a bug the compiler cannot see.

Refactor it to the **State** pattern, the TypeScript way: one class per state and a **closed
union** of them. Each state carries only the data that exists in it and overrides only the
transitions it allows; an abstract base class refuses the rest. `Order` delegates and keeps
the history, and `describe()` becomes a `switch` on the state's literal `name`, which tsc
checks for exhaustiveness.

The visible tests pin today's behaviour and pass before you start: keep them green.

## The target design

In `orderState.ts`:

```ts
abstract class BaseState {                      // not exported
  abstract readonly name: string;
  pay(): OrderState                             // each throws
  ship(tracking: string): OrderState            //   IllegalTransitionError("cannot <action> an order that is <name>")
  deliver(): OrderState
  cancel(reason: string): OrderState
}
export type OrderState = Created | Paid | Shipped | Delivered | Cancelled;
```

| Class | Allows |
| --- | --- |
| `Created` (`totalCents`) | `pay()` → `new Paid(totalCents)`; `cancel(reason)` → `new Cancelled(reason, 0)` |
| `Paid` (`totalCents`) | `ship(tracking)` → `new Shipped(tracking)` (a blank tracking number throws a `RangeError`); `cancel(reason)` → `new Cancelled(reason, totalCents)` |
| `Shipped` (`tracking`) | `deliver()` → `new Delivered(tracking)` |
| `Delivered` (`tracking`) | nothing |
| `Cancelled` (`reason`, `refundedCents`) | nothing |

Each class has `readonly name = "created"` (and so on), a literal type, so a `switch` on
`state.name` narrows to the right class. `erasableSyntaxOnly` is on, so declare the fields and
assign them in the constructor (no parameter properties).

`Order` keeps its constructor and its methods `pay`, `ship`, `deliver`, `cancel`, `status()`
(the state's name in upper case) and `describe()`, and adds `state()` (the current state) and
`history()` (every state it has been in, starting with `Created`, as a copy).

## What the grading tests check

- Every allowed and refused transition, with the old messages; a refused or invalid
  transition leaves the order unchanged.
- The states work on their own: `new Created(300).pay().ship("X").deliver()`.
- Type-level tests (`tests/structure.types.ts`): `OrderState` is exactly the union of the
  five classes, their names are the five literals, and `Shipped` carries only `tracking`.
- `Order` holds only its id and its states (the current one and the history), and has no
  `instanceof` and no comparison with a string literal.
