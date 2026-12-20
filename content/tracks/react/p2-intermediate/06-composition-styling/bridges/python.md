---
from: python
status: draft
concept: "Composition and styling"
from_way: "Template inheritance and includes in Jinja or Django, function decorators, global stylesheets."
native_way: "Components that take children, HOCs that wrap components like decorators, portals and scoped styles."
sensei_tip: "withLoading(Profile) is @with_loading applied to a component: a function in, a wrapped function out, with functools.wraps playing the role of displayName."
---

| Python | React |
| --- | --- |
| `{% block content %}` | `children`, slots |
| `@decorator` | `withX(Component)` |
| `functools.wraps` | `displayName` |
| global CSS | CSS Modules, Tailwind |
