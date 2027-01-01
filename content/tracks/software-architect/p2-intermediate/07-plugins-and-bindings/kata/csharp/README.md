# Plugins and Bindings (C#)

Two architecture styles in miniature: a **microkernel** core that loads plugins, and the
**MVVM** presentation pattern, where a view model holds the state and rules of a screen and the
view only binds to it. Both are tested without any screen.

## 1. The kernel (`Microkernel/Kernel.cs`)

`IPlugin`, `IKernelContext` and `PluginState` are given.

- `Register(plugin)`: a second plugin with the same id is an `ArgumentException`.
- `Start()` starts every plugin once and returns an `OrderedDictionary<string, PluginState>`,
  in the order the plugins were handled:
  - a plugin starts only after every plugin it `Requires`; among plugins that are ready, the
    one registered first goes first;
  - `Start` throwing makes it `Failed`;
  - a requirement that is not registered, `Failed` or `Skipped`, makes it `Skipped`, and
    `Start` is not called;
  - a dependency cycle is an `InvalidOperationException`, before any plugin starts.
- Plugins share **services**, never references to each other. A service is registered under its
  type: `context.Provide<IClock>(clock)` and `context.Lookup<IClock>()`, which returns the
  service or `null`. Providing a type that is already provided throws, so that plugin fails.
  The services of a plugin that fails are discarded. `kernel.Service<IClock>()` looks one up
  from outside.

## 2. The view model (`Mvvm/`)

**`Observable<T>`**: the property `Value` and `Subscribe(listener)`, which calls the listener
with the current value at once, then after every change, and returns an `IDisposable` that
unsubscribes. Setting a value equal to the current one (`EqualityComparer<T>.Default`) notifies
nobody. A listener may unsubscribe while it is being notified.

**`SignUpViewModel`**, for a form with an email, a password and a button, has six observables:
the inputs `Email` and `Password`, both `""` at first, and

| Observable | Rule |
| --- | --- |
| `EmailError` | `null` when the email (trimmed) is empty or valid, otherwise `Enter a valid email`. Valid: no spaces, exactly one `@` with text before it, and after it a `.` that is neither right after the `@` nor the last character |
| `PasswordError` | `null` when empty or at least 8 characters, otherwise `At least 8 characters` |
| `CanSubmit` | email valid, password at least 8 characters, and no submit in progress |
| `Status` | starts as `""` |

`SubmitAsync()`: when `CanSubmit` is false, do nothing and return `false`. Otherwise
`CanSubmit` is `false` **while** `accounts.CreateAsync(trimmed email, password)` runs, `Status`
is `Creating account...` and then `Account created` (the password is cleared, return `true`)
or, on `AccountTakenException`, `Email already registered` (keep the inputs, return `false`).
Whatever happens, the submit is over afterwards. Recompute the derived observables whenever an
input changes, by subscribing to the inputs.
