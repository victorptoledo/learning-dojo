# The Toast

Practice for *Dialog Kit*. A toast is a message that appears above the page and leaves without a click. Write it in
`Toast.tsx`:

```tsx
<Toast message="Saved" onClose={() => setMessage(null)} durationMs={4000} />
```

| Rule |
| --- |
| with `message={null}` it renders nothing |
| with a message it renders `<div role="status" className="toast">` through `createPortal` into `document.body`, outside the parent element |
| inside: the message in a `<span>`, and a button with the accessible name `Close` |
| it calls `onClose` once, `durationMs` after the message appeared (default 4000) |
| a **new message** starts the time again. A new `onClose` function does not |
| while the mouse is over the toast (`onMouseEnter`, `onMouseLeave`) the time stands still; when the mouse leaves, the full time starts again |
| the `Close` button calls `onClose` |

A toast never takes the focus: the person may be typing. `role="status"` makes a screen reader say it when it can.

`onClose` is usually an inline arrow, new on every render. If the effect depends on it, a parent that renders every second
keeps the toast alive for ever. Keep the latest one in a ref, or use `useEffectEvent`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
