---
from: csharp
status: draft
concept: "Composition and styling"
from_way: "Blazor or WPF: RenderFragment and ContentPresenter, Popup controls, styles and resource dictionaries."
native_way: "children and slots, portals, HOCs and hooks, and CSS Modules or utility classes."
sensei_tip: "A Blazor RenderFragment parameter is a React slot prop; Blazor's CSS isolation (Component.razor.css) is the same idea as CSS Modules."
---

| Blazor / WPF | React |
| --- | --- |
| `RenderFragment ChildContent` | `children` |
| `Popup`, overlays | `createPortal` |
| `Component.razor.css` | `Component.module.css` |
| templated components | render props |
