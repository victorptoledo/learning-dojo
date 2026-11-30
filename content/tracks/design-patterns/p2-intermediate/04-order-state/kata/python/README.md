# Order State (Python)

`Order` keeps its status in a string. Every method re-checks it with `==`, `describe()` is an
`if/elif` ladder over the same strings, and the attributes that only exist in one status (the
tracking number, the cancel reason, the refund) sit in the object whether they apply or not.
A typo in a status is a bug nothing catches.

Refactor it to the **State** pattern: one frozen dataclass per state, under a base class
`OrderState` whose default transitions all refuse. Each state carries only the data that
exists in it and overrides only the transitions it allows. `Order` delegates and keeps the
history, and `describe()` becomes a `match` over the state classes.

The visible tests pin today's behaviour and pass before you start: keep them green.

## The target design

In `order_state.py`:

| Class | Allows |
| --- | --- |
| `OrderState` | the base: a class attribute `name`, and `pay()`, `ship(tracking)`, `deliver()`, `cancel(reason)` that all raise `IllegalTransition(f"cannot {action} an order that is {name}")` |
| `Created(total_cents)` | `pay()` → `Paid(total_cents)`; `cancel(reason)` → `Cancelled(reason, 0)` |
| `Paid(total_cents)` | `ship(tracking)` → `Shipped(tracking)` (a `None` or blank tracking number raises `ValueError`); `cancel(reason)` → `Cancelled(reason, total_cents)` |
| `Shipped(tracking)` | `deliver()` → `Delivered(tracking)` |
| `Delivered(tracking)` | nothing |
| `Cancelled(reason, refunded_cents)` | nothing |

Each state is a `@dataclass(frozen=True)` subclass of `OrderState` with its own `name`
("created", "paid" ...) as a plain class attribute, so it is not a field.

`Order(order_id, total_cents)` keeps `pay`, `ship`, `deliver`, `cancel`, `status` (the
state's name in upper case) and `describe()`, and adds the properties `state` (the current
state) and `history` (every state it has been in, starting with `Created`, as a tuple).

## What the grading tests check

- Every allowed and refused transition, with the old messages; a refused or invalid
  transition leaves the order unchanged.
- The states work on their own: `Created(300).pay().ship("X").deliver()`.
- Exactly the five states subclass `OrderState`, each a frozen dataclass.
- `Order` holds only its id and its states (the current one and the history); it has no `==`
  or `!=` and no `isinstance`, and `describe()` uses `match`.
