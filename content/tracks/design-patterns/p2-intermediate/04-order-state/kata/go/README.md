# Order State (Go)

`Order` keeps its status in a string. Every method re-checks it with `==`, `Describe()` is
an `if/else` ladder over the same strings, and the fields that only exist in one status (the
tracking number, the cancel reason, the refund) sit in the struct whether they apply or not.
A typo in a status is a bug the compiler cannot see.

Refactor it to the **State** pattern, the Go way: an interface closed by an unexported marker
method, and one comparable struct per state. Each state carries only the data that exists in
it, allows its own transitions and refuses the others (a small helper builds the refusal).
`Order` delegates and keeps the history, and `Describe()` becomes a type switch.

The visible tests pin today's behaviour and pass before you start: keep them green.

## The target design

In `state.go`:

```go
type OrderState interface {
	Name() string                             // "created", "paid", ...
	Pay() (OrderState, error)                 // a refused transition returns
	Ship(tracking string) (OrderState, error) //   &TransitionError{Action: "pay", State: s.Name()}
	Deliver() (OrderState, error)
	Cancel(reason string) (OrderState, error)
	isOrderState()                            // only this package's states have it
}
```

| Struct | Allows |
| --- | --- |
| `Created{TotalCents}` | `Pay()` → `Paid{TotalCents}`; `Cancel(reason)` → `Cancelled{Reason: reason}` |
| `Paid{TotalCents}` | `Ship(tracking)` → `Shipped{Tracking}` (a blank tracking number returns `ErrNoTracking`); `Cancel(reason)` → `Cancelled{reason, TotalCents}` |
| `Shipped{Tracking}` | `Deliver()` → `Delivered{Tracking}` |
| `Delivered{Tracking}` | nothing |
| `Cancelled{Reason, RefundedCents}` | nothing |

States are values: `order.State() == orders.Paid{TotalCents: 500}` works.

`Order` keeps `NewOrder`, `Pay`, `Ship`, `Deliver`, `Cancel` (each returns an error),
`Status()` (the state's name in upper case) and `Describe()`, and adds `State()` and
`History()` (every state it has been in, starting with `Created`, as a copy).

## What the grading tests check

- Every allowed and refused transition, with the old messages; a refused or invalid
  transition leaves the order unchanged.
- The states work on their own: `Created{300}.Pay()`, then `Ship("X")`, then `Deliver()`.
- `OrderState` has an unexported method, `state.go` gives it to exactly the five states, and
  each state is a comparable struct.
- `Order` holds only its id and its states (the current one and the history); `order.go`
  has no comparison with a string literal and no `switch` on a value (only a type switch).
- `go vet` and `gofmt` are happy.
