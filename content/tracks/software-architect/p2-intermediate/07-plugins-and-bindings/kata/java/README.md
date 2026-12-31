# Plugins and Bindings

Two architecture styles in miniature: a **microkernel** core that loads plugins, and the
**MVVM** presentation pattern, where a view model holds the state and rules of a screen and the
view only binds to it. Both packages are tested headless.

## 1. `dojo.kernel.Kernel`

`Plugin`, `KernelContext` and `PluginState` are given.

- `register(plugin)`: a second plugin with the same id is an `IllegalArgumentException`.
- `start()` starts every plugin once and returns a `Map<String, PluginState>` whose iteration
  order is the order plugins were handled:
  - a plugin starts only after every plugin it `requires()`; among plugins that are ready, the one
    registered first goes first;
  - `start` throwing → `FAILED`;
  - a requirement that is not registered, `FAILED` or `SKIPPED` → `SKIPPED`, and `start` is not
    called;
  - a dependency cycle → `IllegalStateException`, before any plugin starts.
- Plugins share **services**, never references to each other: `context.provide(type, service)`
  and `context.lookup(type)`. Providing a type that is already provided makes that `start` fail.
  The services of a plugin that fails are discarded. `kernel.service(type)` looks one up from
  outside.

## 2. `dojo.mvvm`

**`Observable<T>`**: `get`, `set`, and `subscribe(listener)`, which calls the listener with the
current value at once, then after every change, and returns a `Runnable` that unsubscribes.
`set` with a value equal to the current one (`Objects.equals`, `null` included) notifies nobody.
A listener may unsubscribe while it is being notified.

**`SignUpViewModel`**, for a form with an email, a password and a button:

| Observable | Rule |
| --- | --- |
| `emailError` | `null` when the email (trimmed) is empty or valid, otherwise `Enter a valid email`. Valid: no spaces, exactly one `@` with text before it, and after it a `.` that is not right after the `@` and not the last character |
| `passwordError` | `null` when empty or at least 8 characters, otherwise `At least 8 characters` |
| `canSubmit` | email valid, password at least 8 characters, and no submit in progress |
| `status` | starts as `""` |

`submit()`: when `canSubmit` is false, do nothing and return `false`. Otherwise `canSubmit` is
`false` **while** `AccountService.create(trimmed email, password)` runs, `status` is
`Creating account...` and then `Account created` (the password is cleared, return `true`) or,
on `AccountTakenException`, `Email already registered` (keep the inputs, return `false`).
Recompute the derived observables whenever an input changes, by subscribing to the inputs.

There are 2 tests in `src/test/java/dojo/PluginsAndBindingsTest.java` and 11 hidden ones.
