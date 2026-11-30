The tree is immutable, so a change is a new tree. Copying all of it for every edit is wasteful
and makes "what changed?" hard to answer. Write `Rewrite`, whose results **share** every subtree
they do not change.

| Method | Does |
|---|---|
| `map(node, change) -> Node` | bottom-up: rewrites the children first, rebuilds a document or section only when one of its children came back as a different object, then returns `change.apply` of that node |
| `filter(document, keep) -> Document` | bottom-up too: filters the children of each section first, then drops every child (at any depth) for which `keep` is false; the document itself is always kept |
| `altTextFallback(document)` | `map` that turns every image with an empty `alt` into the paragraph `[image: SRC]` |
| `dropEmptySections(document)` | `filter` that drops sections with no children, including the ones left empty by the filter itself |

"The same" means the same object: when nothing changes, each method returns its argument
itself, and when something deep changes, the siblings on the way up are the original objects.
The original tree never changes.

> [!TIP]
> Compare children with `!=`, not `equals`: a rewrite that returns an equal copy still counts as
> a change, and that is the caller's choice.
