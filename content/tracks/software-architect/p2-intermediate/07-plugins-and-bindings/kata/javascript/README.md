# Plugins and Bindings (TypeScript)

Two architecture styles in miniature: a **microkernel** core that loads plugins, and the
**MVVM** presentation pattern, where a view model holds the state and rules of a screen and the
view only binds to it. Both are tested without any screen.

## 1. The kernel (`microkernel/kernel.ts`)

`Plugin`, `KernelContext`, `PluginState` and `ServiceKey` are given.

- `register(plugin)`: a second plugin with the same id is a `RangeError`.
- `start()` starts every plugin once and returns a `Map` from id to `PluginState`, in the order
  the plugins were handled:
  - a plugin starts only after every plugin it `requires`; among plugins that are ready, the
    one registered first goes first;
  - `start` throwing makes it `"failed"`;
  - a requirement that is not registered, `"failed"` or `"skipped"`, makes it `"skipped"`, and
    `start` is not called;
  - a dependency cycle is an `Error`, before any plugin starts.
- Plugins share **services**, never references to each other. Types do not exist at run time,
  so a service is registered under a typed key: `const CLOCK = serviceKey<Clock>("clock")`,
  then `context.provide(CLOCK, clock)` and `context.lookup(CLOCK)`, which returns the service
  or `undefined`. Two keys are the same only when they are the same object. Providing a key
  that is already provided throws, so that plugin fails. The services of a plugin that fails
  are discarded. `kernel.service(CLOCK)` looks one up from outside.

## 2. The view model (`mvvm/`)

**`Observable<T>`**: the accessor `value` and `subscribe(listener)`, which calls the listener
with the current value at once, then after every change, and returns a function that
unsubscribes. Setting a value equal to the current one (`Object.is`) notifies nobody. A
listener may unsubscribe while it is being notified.

**`SignUpViewModel`**, for a form with an email, a password and a button, has six observables:
the inputs `email` and `password`, both `""` at first, and

| Observable | Rule |
| --- | --- |
| `emailError` | `undefined` when the email (trimmed) is empty or valid, otherwise `Enter a valid email`. Valid: no spaces, exactly one `@` with text before it, and after it a `.` that is neither right after the `@` nor the last character |
| `passwordError` | `undefined` when empty or at least 8 characters, otherwise `At least 8 characters` |
| `canSubmit` | email valid, password at least 8 characters, and no submit in progress |
| `status` | starts as `""` |

`submit()` is asynchronous: when `canSubmit` is false, do nothing and resolve to `false`.
Otherwise `canSubmit` is `false` **while** `accounts.create(trimmed email, password)` is
pending, `status` is `Creating account...` and then `Account created` (the password is cleared,
resolve to `true`) or, on `AccountTakenError`, `Email already registered` (keep the inputs,
resolve to `false`). Whatever happens, the submit is over afterwards. Recompute the derived
observables whenever an input changes, by subscribing to the inputs.
