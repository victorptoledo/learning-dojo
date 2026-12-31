# The Schema From the Class

Practice for *Structured Extraction*. There, the schema was a big dictionary. Beside it, your program has a class with the same fields, and one day they are different. Write `forms.py`: it makes the schema from a dataclass, and turns the answer of the model into an object.

**`schema_of(cls) -> dict`** for a dataclass:

```python
{"type": "object", "properties": {...}, "required": [...], "additionalProperties": False}
```

| Python type | Schema |
| --- | --- |
| `str`, `int`, `float`, `bool` | `{"type": "string"}`, `integer`, `number`, `boolean` |
| `list[X]` | `{"type": "array", "items": …}` |
| `Literal["a", "b"]` | `{"type": "string", "enum": ["a", "b"]}` (only texts) |
| `X \| None` | `{"anyOf": [schema of X, {"type": "null"}]}` |
| another dataclass | its own schema |

- `required` has the fields **without** a default value, in their order.
- `field(metadata={"description": "…"})` puts a `description` into the schema of this field. Models read it, and it helps more than anything in the prompt.
- Another type: `TypeError` with the name of the field.

**`build(cls, data)`** makes the object from a dictionary, also the objects inside. It checks every type like the schema: `True` is no number, an `int` is fine for a `float` (and becomes one), and a `Literal` must be one of its values. A missing field gets its default value. All problems raise a `ValueError` with the **path**: `steps[1].minutes: expected integer`, `title: missing`, `color: unknown field`, `size: expected one of small, large`, `ingredients: expected array`. The first problem is enough: missing fields first, then unknown ones, then the values in the order of the class.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
