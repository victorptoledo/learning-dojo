Describe tools and check the calls a model makes. `Tool(name, description, parameters, fn)` and
`TYPES` are given.

| Name | Does |
| --- | --- |
| `validate(schema, value, path="$")` | a list of `"path: message"` errors, empty when the value fits |
| `tool_definitions(tools)` | `{"name", "description", "input_schema"}` per tool, **sorted by name**, so the prompt prefix does not change when the list order does |
| `call_tool(tools, call)` | a `tool_result` block for a `tool_use` block `{"id", "name", "input"}` |

**Validation** supports `type` (the names in `TYPES`: a `bool` is neither an integer nor a
number, and `3.0` is not an integer), `enum`, `minimum`, `maximum`, `items` for arrays (paths
`$.guests[1]`), and for objects `required` (`$.city: required`), `properties` (paths
`$.city`) and `additionalProperties: false` (`$.pets: not allowed`). A wrong type is the only
error reported for that value (`$: expected integer`); otherwise report everything, in this
order: enum (`must be one of single, double`), minimum (`must be at least 1`), maximum (`must be
at most 30`), array items, missing required properties in `required` order, then the value's
own properties in their order.

**Calling.** The result is `{"type": "tool_result", "tool_use_id", "content", "is_error"}`:

| Case | `content` | `is_error` |
| --- | --- | --- |
| no such tool | `unknown tool 'x'; available: a, b` (sorted) | true |
| invalid input | `invalid input: ` and the errors joined by `; ` | true |
| `fn(**input)` raises | `error: ` and the exception's message | true |
| it returns | the string, or anything else as JSON with sorted keys | false |

> [!TIP]
> An error the model can read is a chance to fix the call. "invalid input: $.nights: required"
> gets a corrected call on the next turn; a stack trace gets a confused apology.
