---
from: javascript
status: draft
concept: "Composition and styling"
from_way: "Appending overlays to document.body by hand, mixins, and global stylesheets."
native_way: "createPortal keeps overlays in the React tree, hooks and HOCs replace mixins, and CSS is scoped."
sensei_tip: "document.body.appendChild(modal) loses React's context and event bubbling; createPortal keeps both."
---

| Vanilla JS | React |
| --- | --- |
| `document.body.append(el)` | `createPortal(jsx, document.body)` |
| mixins | custom hooks, HOCs |
| `el.classList.toggle` | `cx(...)` / `clsx` |
| `<dialog>.showModal()` | still a good choice inside React |
