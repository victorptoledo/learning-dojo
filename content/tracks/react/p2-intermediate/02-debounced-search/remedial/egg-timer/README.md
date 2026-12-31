# The Egg Timer

Practice for *Debounced Search*. An effect with a timer again, this time one that repeats.

**`useInterval(callback, delayMs)`** (`useInterval.ts`)

- calls the **latest** `callback` the component passed, every `delayMs` milliseconds;
- does nothing while `delayMs` is `null`; that is how a component pauses it;
- a new `callback` on every render must **not** restart the interval. Only a new `delayMs` does;
- clears the interval on unmount.

**`<EggTimer seconds={180} />`** (`EggTimer.tsx`) shows:

- `<p role="timer">3:00</p>`: minutes, a colon, seconds with two digits;
- one button: **Start** at first, **Pause** while it runs, **Go on** while it is paused;
- at zero it stops, and `<p role="alert">Your egg is ready</p>` replaces the button.

It counts down one second at a time. Use `useInterval(tick, running ? 1000 : null)`.

The usual trick for "the latest callback": keep it in a ref that an effect updates after every render, or use
`useEffectEvent` from React 19.2. Then the effect with `setInterval` depends on `delayMs` alone.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
