---
from: go
status: draft
concept: "Composition and styling"
from_way: "html/template with nested templates, and middleware that wraps http.Handler."
native_way: "Components with children, and HOCs that wrap components the way middleware wraps handlers."
sensei_tip: "withLoading(Profile) has the shape of func logging(next http.Handler) http.Handler: take the inner thing, return one that does a little more and then delegates."
---

| Go | React |
| --- | --- |
| `{{template "body" .}}` | `children` |
| middleware `func(http.Handler) http.Handler` | HOC |
| `template.HTML` blocks | portals render elsewhere |
| static CSS | CSS Modules, utility classes |
