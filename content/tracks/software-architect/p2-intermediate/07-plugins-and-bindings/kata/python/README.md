# Plugins and Bindings (Python)

Two architecture styles in miniature: a **microkernel** core that loads plugins, and the
**MVVM** presentation pattern, where a view model holds the state and rules of a screen and the
view only binds to it. Both are tested without any screen.

## 1. The kernel (`microkernel/kernel.py`)

`Plugin`, `KernelContext` and `PluginState` are given.

- `register(plugin)`: a second plugin with the same id is a `ValueError`.
- `start()` starts every plugin once and returns a `dict` from id to `PluginState`, in the
  order the plugins were handled:
  - a plugin starts only after every plugin it `requires`; among plugins that are ready, the
    one registered first goes first;
  - `start` raising makes it `FAILED`;
  - a requirement that is not registered, `FAILED` or `SKIPPED`, makes it `SKIPPED`, and
    `start` is not called;
  - a dependency cycle is a `RuntimeError`, before any plugin starts.
- Plugins share **services**, never references to each other. A service is registered under its
  type: `context.provide(Clock, clock)` and `context.lookup(Clock)`, which returns the service
  or `None`. Providing a type that is already provided raises, so that plugin fails. The
  services of a plugin that fails are discarded. `kernel.service(Clock)` looks one up from
  outside.

## 2. The view model (`mvvm/`)

**`Observable[T]`**: the property `value` and `subscribe(listener)`, which calls the listener
with the current value at once, then after every change, and returns a function that
unsubscribes. Setting a value equal to the current one (`==`) notifies nobody. A listener may
unsubscribe while it is being notified.

**`SignUpViewModel`**, for a form with an email, a password and a button, has six observables:
the inputs `email` and `password`, both `""` at first, and

| Observable | Rule |
| --- | --- |
| `email_error` | `None` when the email (trimmed) is empty or valid, otherwise `Enter a valid email`. Valid: no spaces, exactly one `@` with text before it, and after it a `.` that is neither right after the `@` nor the last character |
| `password_error` | `None` when empty or at least 8 characters, otherwise `At least 8 characters` |
| `can_submit` | email valid, password at least 8 characters, and no submit in progress |
| `status` | starts as `""` |

`submit()`: when `can_submit` is false, do nothing and return `False`. Otherwise `can_submit`
is `False` **while** `accounts.create(trimmed email, password)` runs, `status` is
`Creating account...` and then `Account created` (the password is cleared, return `True`) or,
on `AccountTakenError`, `Email already registered` (keep the inputs, return `False`). Whatever
happens, the submit is over afterwards. Recompute the derived observables whenever an input
changes, by subscribing to the inputs.
