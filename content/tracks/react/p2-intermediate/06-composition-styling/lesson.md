# Composition Patterns, Portals and Styling

React components are combined, not inherited. This lesson covers the patterns for doing that
well, from `children` to compound components and higher-order components; portals for content
that must escape its parent's box; refs that reach the DOM; and the main ways to style
components, with their trade-offs.

## Composition patterns

- **`children` and slots**: pass elements in, as props.
  ```tsx
  <Card header={<h2>Plan</h2>} footer={<Button>Upgrade</Button>}>Details…</Card>
  ```
  This solves most "prop drilling" for layout: the middle component does not need to know what
  it wraps.
- **Compound components**: a parent and children that share state through context, giving users
  a declarative API.
  ```tsx
  <Tabs defaultValue="a">
    <Tabs.List><Tabs.Tab value="a">A</Tabs.Tab><Tabs.Tab value="b">B</Tabs.Tab></Tabs.List>
    <Tabs.Panel value="a">…</Tabs.Panel>
  </Tabs>
  ```
- **Render props**: a function prop that returns what to render, such as
  `<List items={items} renderItem={(item) => <Row {...item} />} />`. Still common for
  virtualised lists and headless libraries.
- **Higher-order components (HOCs)**: a function that takes a component and returns a new one
  with extra behaviour.
  ```tsx
  const ProfileWithLoading = withLoading(Profile); // <ProfileWithLoading loading={isLoading} user={u} />
  ```
  HOCs were the main reuse pattern before hooks (Redux `connect`, `withRouter`). Their costs are
  wrapper nesting in DevTools, props colliding by name, and awkward typing. Today **custom hooks**
  share logic and HOCs remain for wrapping a component's **rendering** (permission gates,
  loading states, error boundaries) or for libraries. Give a HOC a `displayName` such as
  `withLoading(Profile)` and pass unrelated props through untouched.
- **Headless components**: logic and accessibility without markup or styles (Radix, React Aria,
  Headless UI, TanStack Table); you bring the look.

## Refs to DOM nodes

A ref holds a value across renders without causing one; attached to an element, it holds the
DOM node:

```tsx
const inputRef = useRef<HTMLInputElement>(null);
<input ref={inputRef} />;
inputRef.current?.focus();
```

In React 19 a function component receives `ref` as an ordinary prop, so `forwardRef` is only
needed for older versions. `useImperativeHandle` exposes a small API (`open()`, `focus()`)
instead of the raw node. Reach for refs for focus, measuring, scrolling and integrating
non-React libraries, not for data that should be state.

## Portals

`createPortal(children, domNode)` renders children into another DOM node, usually
`document.body`, while they stay in the **same React tree**:

```tsx
return createPortal(<div role="dialog" aria-modal="true">…</div>, document.body);
```

- **Why**: modals, toasts, tooltips and menus must escape a parent's `overflow: hidden`,
  `transform` or stacking context (`z-index`).
- **Events bubble through the React tree**, not the DOM: a click inside a portalled modal
  reaches `onClick` handlers on its React ancestors. Context also flows through.
- **Accessibility is your job**: an accessible name (`aria-labelledby` on the title), focus moved
  into the dialog and returned on close, `Escape` to close, focus kept inside while open (a
  focus trap or the `inert` attribute on the rest of the page), and the background not
  scrollable. The native `<dialog>` element with `showModal()` gives much of this for free:
  prefer it, or a headless library, over a hand-rolled modal in production.
- In server rendering, portals need the target node, so render them after mounting on the client.

## Styling strategies

| Approach | How | Strengths | Costs |
| --- | --- | --- | --- |
| Global CSS with a naming convention (BEM) | `.card__title--active` in `.css` files | no tooling, fast | global names collide; dead CSS is hard to find |
| **CSS Modules** | `import styles from "./Card.module.css"`, `className={styles.title}` | class names scoped by the build, plain CSS | conditional classes need a helper |
| CSS-in-JS with runtime (styled-components, Emotion) | styles written in JavaScript, injected at run time | dynamic styles from props, co-location | run-time cost, problems with server components and streaming |
| Zero-runtime CSS-in-JS (vanilla-extract, Panda, StyleX) | typed styles compiled to static CSS | type safety without run-time cost | build setup |
| **Utility-first** (Tailwind CSS) | `className="flex gap-2 rounded-lg px-4"` | fast to write, consistent scale, tiny CSS | long class lists; design tokens live in config |
| Inline `style` | `style={{ width: pct + "%" }}` | truly dynamic values | no pseudo-classes or media queries |

Whatever you choose, **design tokens** (colours, spacing, type scale) as CSS custom properties
keep it consistent, and conditional classes are composed with a small helper (`clsx`, or the
kata's `cx`):

```tsx
<button className={cx(styles.button, { [styles.primary]: primary, [styles.busy]: busy })} />
```

Style state with attributes the browser already has when you can (`:disabled`,
`[aria-selected="true"]`, `:focus-visible`), so styles and accessibility agree.

## Summary

- Compose with `children`, slots, compound components and render props; share logic with custom
  hooks, and keep HOCs for wrapping rendering, with a `displayName`.
- Refs reach DOM nodes for focus and measurement; in React 19 `ref` is a normal prop.
- Portals render elsewhere in the DOM but stay in the React tree for events and context; dialogs
  need focus management, `Escape` and an accessible name.
- Pick a styling approach for its trade-offs; CSS Modules and utility classes are common
  defaults, with tokens and a class-name helper.

## Further reading

- React docs, "createPortal": <https://react.dev/reference/react-dom/createPortal>
- React docs, "Passing JSX as children": <https://react.dev/learn/passing-props-to-a-component#passing-jsx-as-children>
- React docs, "Manipulating the DOM with Refs": <https://react.dev/learn/manipulating-the-dom-with-refs>
- WAI-ARIA Authoring Practices, "Dialog (Modal) Pattern": <https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/>
- MDN, "The Dialog element": <https://developer.mozilla.org/en-US/docs/Web/HTML/Element/dialog>
- CSS Modules: <https://github.com/css-modules/css-modules>
