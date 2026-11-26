# Order State (C#)

`Order` keeps its status in a `string`. Every method re-checks it with `==`, `Describe()` is
an `if` ladder over the same strings, and the fields that only exist in one status (the
tracking number, the cancel reason, the refund) sit in the class whether they apply or not.
A typo in a status is a bug the compiler cannot see.

Refactor it to the **State** pattern, the C# way: a **closed family of records**. An abstract
record `OrderState` with a private constructor, and one sealed record per state nested inside
it, so no other type can join the family. Each state carries only the data that exists in it
and overrides only the transitions it allows; the base refuses the rest. `Order` delegates and
keeps the history, and `Describe()` becomes a `switch` expression over the state's type.

The visible tests pin today's behaviour and pass before you start: keep them green.

## The target design

```csharp
public abstract record OrderState
{
    private OrderState() { }
    public abstract string Name { get; }               // "created", "paid", ...
    public virtual OrderState Pay()                    // each throws
    public virtual OrderState Ship(string? tracking)   //   InvalidOperationException($"cannot {action} an order that is {Name}")
    public virtual OrderState Deliver()
    public virtual OrderState Cancel(string reason)

    public sealed record Created(long TotalCents) : OrderState { ... }
    // Paid, Shipped, Delivered, Cancelled
}
```

| Record | Allows |
| --- | --- |
| `Created(long TotalCents)` | `Pay()` → `Paid(TotalCents)`; `Cancel(reason)` → `Cancelled(reason, 0)` |
| `Paid(long TotalCents)` | `Ship(tracking)` → `Shipped(tracking)` (a `null` or blank tracking number throws `ArgumentException`); `Cancel(reason)` → `Cancelled(reason, TotalCents)` |
| `Shipped(string Tracking)` | `Deliver()` → `Delivered(Tracking)` |
| `Delivered(string Tracking)` | nothing |
| `Cancelled(string Reason, long RefundedCents)` | nothing |

`using static Dojo.OrderState;` lets you write `new Paid(500)` instead of
`new OrderState.Paid(500)`.

`Order` keeps its constructor and `Pay`, `Ship`, `Deliver`, `Cancel`, `Status` (the state's
name in upper case) and `Describe()`, and adds `State` (the current state) and
`IReadOnlyList<OrderState> History` (every state it has been in, starting with `Created`,
read-only).

## What the grading tests check

- Every allowed and refused transition, with the old messages; a refused or invalid
  transition leaves the order unchanged.
- The states work on their own: `new Created(300).Pay().Ship("X").Deliver()`.
- `OrderState` is an abstract record whose own constructor is private, and exactly the five
  sealed records nested in it derive from it.
- `Order` holds only its id and its states (the current one and the history); it has no
  string comparison, no `Equals`, no `is` checks on the states and no `GetType()`.
