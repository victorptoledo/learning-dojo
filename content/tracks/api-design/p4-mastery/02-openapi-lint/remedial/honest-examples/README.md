# Honest Examples

Practice for *OpenAPI Linter*. Developers copy the example, not the schema. So the example has to be right. Write `Examples.check(Map<String, Object> schema, Object example)`, which returns a list of what is wrong. JSON is Java objects here: `Map`, `List`, `String`, `Integer`, `Double`, `Boolean`, `null`.

The schema uses a small part of JSON Schema. A keyword that is not there allows everything:

| Keyword | What is wrong |
| --- | --- |
| `type`: `object`, `array`, `string`, `integer`, `number`, `boolean`, `null` | `expected integer but got string`. Nothing more is checked for this value |
| `enum`: a list | `"red" is not one of the allowed values` |
| `minimum`, `maximum` | `3 is less than 5`, `9 is more than 8` |
| `maxLength` | `is longer than 10` |
| `required`: names | `is missing`, at the path of the member |
| `properties`: a schema for each name | what is wrong inside |
| `additionalProperties: false` | `is not in the schema`, at the path of the member |
| `items`: a schema | what is wrong in each item |

- Each finding is a `Finding(path, text)`. The path is a JSON pointer: `""` for the whole, `/pets/0/name` deeper inside. In a name, `~` becomes `~0` and `/` becomes `~1`.
- `integer` fits a `number` too, and `2.0` is an `integer`: JSON has only one kind of numbers.
- Names of types in the text: a number without a fraction is `integer`, with one it is `number`.
- The order: the keywords of one value in the order of the table (for `required`, in the order of its list), then the members in the order of `properties`, then the members that are not in the schema, in the order of the example.
- Values in the text look like JSON: strings in quotes, everything else with `String.valueOf`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
