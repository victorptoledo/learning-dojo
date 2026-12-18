---
from: javascript
status: draft
concept: "Architecture styles"
from_way: "One single-page app and one Express server for every product."
native_way: "Styles by need: plugin hosts, stream pipelines, component state that behaves like MVVM, micro-frontends for many teams."
sensei_tip: "A React component rendering from state, with hooks holding the logic, is MVVM in practice: test the hook (the view model) without rendering anything."
---

| Style | JavaScript example |
| --- | --- |
| microkernel | VS Code extensions, webpack and Vite plugins |
| pipeline | Node streams `pipeline()`, Gulp |
| MVVM | Vue reactivity, Angular bindings, React state and hooks |
| micro-frontends | Module Federation, import maps, single-spa |
| reactive | RxJS |
