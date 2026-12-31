# The Joke Box

Practice for *Resource Loader*. One promise, no cache and no error boundary. Write two components in `JokeBox.tsx`.

**`Joke({ promise })`** reads the text with `use(promise)` and renders it in a `<blockquote>`.

**`JokeBox({ loadJoke })`**

| Moment | The page shows |
| --- | --- |
| first load | `<p role="status">Thinking…</p>`, the `fallback` of a `<Suspense>`, and the button |
| the joke is here | the `Joke`, and a button **Another one** |
| after a click | the **old** joke stays, and the button is `disabled` until the new one arrives |

- Call `loadJoke()` once for the first joke and once per click. Keep the promise in state: `useState(() => loadJoke())`. A
  promise made during the render would be a new one each time, and `use` would wait for ever.
- After a click, set the new promise inside `startTransition` from `useTransition()`. Its `isPending` tells you when to disable
  the button. Without a transition, React would show "Thinking…" again and the page would jump.

`use` is not like the other hooks: it may stand in a condition. While the promise is pending, the component stops there, and
the nearest `<Suspense>` above it shows its fallback.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
