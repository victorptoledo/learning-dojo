# Dialog Kit

Three small building blocks from the lesson: a modal rendered through a **portal**, a
**higher-order component**, and a class-name helper for **CSS** strategies such as BEM, CSS
Modules and utility classes.

## 1. `Modal.tsx`

`<Modal open title onClose container?>children</Modal>`:

- Closed: renders nothing. Open: renders with `createPortal` into `container`, or
  `document.body` when there is none, so the dialog is **outside** the app's DOM (no clipping by
  `overflow: hidden`, no `z-index` fights).
- Markup: a backdrop `<div data-testid="backdrop">` containing
  `<div role="dialog" aria-modal="true" aria-labelledby=...>` whose first child is an `<h2>` with
  the title, so the dialog's accessible name is the title (use `useId`).
- When it opens, focus moves **into** the dialog (give it `tabIndex={-1}` and a ref); when it
  closes or unmounts, focus goes **back** to the element that had it before.
- `Escape` calls `onClose`, through a `keydown` listener on `document` that exists only while
  the dialog is open.
- A click on the backdrop itself calls `onClose`; clicks inside the dialog do not.

## 2. `withLoading.tsx`

`withLoading(Component)` returns a component that takes the wrapped component's props **plus**
a required `loading: boolean`:

- `loading` true: render `<p role="status">Loading…</p>` instead of the component;
- otherwise render the component with its own props, **without** `loading`;
- set `displayName` to `withLoading(<name>)`, using the wrapped component's `displayName` or
  `name`, or `withLoading(Component)` when it has neither.

## 3. `cx.ts`

`cx(...values)` joins class names: strings as they are, objects by their truthy keys, arrays
flattened (at any depth), and `false`, `null`, `undefined` and `""` skipped. For example
`cx("btn", { "btn--primary": primary, "btn--wide": wide })`.

There are 2 tests in `tests/visible.test.tsx` and 14 hidden ones. The type checker runs too:
the wrapped component must require `loading`.
