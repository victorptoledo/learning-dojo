# Ask the Screen

Practice for *Checkpoint 3*. The store of the parent kata was yours. This one belongs to the browser:
`window.matchMedia("(max-width: 600px)")` knows if the window is narrow and tells you when that changes.

**`useMediaQuery(query)`** (`useMediaQuery.ts`) returns `true` while the query matches and renders the component again when the
answer changes. Use `useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot)`:

- `subscribe(notify)` adds `notify` as a listener for the `change` event of `matchMedia(query)` and returns a function that
  removes it;
- `getSnapshot()` returns `matchMedia(query).matches`;
- `getServerSnapshot()` returns `false`, because there is no window on a server;
- React subscribes again when `subscribe` is a **new function**. Keep the same one until `query` changes (`useCallback`).

**`<Navigation links={[...]} />`** (`Navigation.tsx`) uses it with `(max-width: 600px)`:

- on a wide screen: a `<nav aria-label="Main">` with one `<a href>` per link;
- on a narrow one: first only a button **Menu** with `aria-expanded`; the `<nav>` is in the page while the menu is open;
- a menu that was open is closed when the window gets wide and then narrow again.

Why not `useState` and `useEffect`? Between the first render and the effect, the value can change and nobody hears it.
`useSyncExternalStore` checks again after subscribing.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
