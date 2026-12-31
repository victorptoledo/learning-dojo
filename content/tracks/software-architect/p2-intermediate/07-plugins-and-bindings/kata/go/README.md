# Plugins and Bindings (Go)

Two architecture styles in miniature: a **microkernel** core that loads plugins, and the
**MVVM** presentation pattern, where a view model holds the state and rules of a screen and the
view only binds to it. Both are tested without any screen.

## 1. The kernel (package `kernel`)

`Plugin`, `State` and `Result` are given.

- `Register(plugin)`: a second plugin with the same id is an error.
- `Start()` starts every plugin once and returns a `[]Result` (an id and a state), in the order
  the plugins were handled:
  - a plugin starts only after every plugin it `Requires()`; among plugins that are ready, the
    one registered first goes first;
  - `Start` returning an error makes it `Failed`;
  - a requirement that is not registered, `Failed` or `Skipped`, makes it `Skipped`, and
    `Start` is not called;
  - a dependency cycle is an error, before any plugin starts.
- Plugins share **services**, never references to each other. A service is registered under its
  type: `kernel.Provide[Clock](context, clock)`, which returns an error, and
  `kernel.Lookup[Clock](context)`, which returns the service and whether it exists. Providing a
  type that is already provided is an error, so that plugin fails. The services of a plugin
  that fails are discarded. `kernel.Service[Clock](k)` looks one up from outside.

## 2. The view model (package `mvvm`)

**`Observable[T]`**: `Get`, `Set` and `Subscribe(listener)`, which calls the listener with the
current value at once, then after every change, and returns a function that unsubscribes.
Setting a value equal to the current one (`==`, so `T` is `comparable`) notifies nobody. A
listener may unsubscribe while it is being notified.

**`SignUpViewModel`**, for a form with an email, a password and a button, has six observables:
the inputs `Email` and `Password`, both `""` at first, and

| Observable | Rule |
| --- | --- |
| `EmailError` | `""` when the email (trimmed) is empty or valid, otherwise `Enter a valid email`. Valid: no spaces, exactly one `@` with text before it, and after it a `.` that is neither right after the `@` nor the last character |
| `PasswordError` | `""` when empty or at least 8 characters, otherwise `At least 8 characters` |
| `CanSubmit` | email valid, password at least 8 characters, and no submit in progress |
| `Status` | starts as `""` |

`Submit()`: when `CanSubmit` is false, do nothing and return `false, nil`. Otherwise
`CanSubmit` is `false` **while** `accounts.Create(trimmed email, password)` runs, `Status` is
`Creating account...` and then `Account created` (the password is cleared, return `true, nil`)
or, on `ErrAccountTaken`, `Email already registered` (keep the inputs, return `false, nil`).
Any other error is returned, with the status back at `""`. Whatever happens, the submit is over
afterwards. Recompute the derived observables whenever an input changes, by subscribing to the
inputs.
