Write `C4Model`, a C4 model as code, and the views drawn from it (in the C4-PlantUML style).

| Member | Does |
| --- | --- |
| `person(id, name, description)`, `system(id, name, description, external)` | add elements |
| `container(id, system, name, technology, description)` | a container inside a system (not a person or a container) |
| `relate(from, to, description, technology)` | a relationship between known elements |
| `validate()` | problems, as text |
| `contextView(system)`, `containerView(system)` | the lines of a view |

Ids are unique, and every misuse above is an `IllegalArgumentException`.

**`validate`**: for each element in order, `<id> has no description`, and for a container
`<id> has no technology`; then for each relationship, `<from> -> <to> has no description`, and
between two containers `<from> -> <to> has no technology`.

**Context view**: lift each relationship to systems (a container counts as its system); keep
those that touch the given system and are not inside it. Declare the elements involved in model
order (`Person(id, "Name")`, `System(...)`, `System_Ext(...)`), then one `Rel(from, to,
"description")` per pair, in first-seen order, joining different descriptions with `; `.

**Container view**: first `System_Boundary(id, "Name")`; then, in model order, the system's
containers and every element in a relationship with one of them (`Container(id, "Name",
"Technology")`); then each such relationship as it is, adding `, "technology"` when it has one.
