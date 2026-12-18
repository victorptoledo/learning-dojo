---
from: java
status: draft
concept: "Composition and styling"
from_way: "Swing or JavaFX components extended by inheritance, decorators, and CSS for JavaFX."
native_way: "Components combined by composition, HOCs as decorators of components, portals for overlays, and scoped CSS."
sensei_tip: "A higher-order component is the Decorator pattern applied to a component: it wraps, adds behaviour, and keeps the same interface plus a little more."
---

| Java | React |
| --- | --- |
| subclass a component | compose with `children` |
| Decorator pattern | higher-order component |
| `JLayeredPane`, popups | `createPortal` |
| JavaFX stylesheets | CSS Modules, utility classes |
