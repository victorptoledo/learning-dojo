# Will It Break?

Practice for *Checkpoint 2*. Somebody makes a field optional, "a small change", and a hundred apps crash. Let a program look at every change before the release. Write `Compat.breaking(Shape before, Shape after)`.

A `Shape` describes the messages of one operation: the fields of the **request** and those of the **response**. A `Field` has a `type` (`string`, `int`, …), `required`, and `values`: the allowed values of an enum, or an empty set when everything is allowed.

The same change can be harmless on one side and terrible on the other. The client **writes** requests and **reads** responses:

| Change | Request | Response |
| --- | --- | --- |
| a new optional field | fine | fine |
| a new required field | `request.city: new required field` | fine |
| a field is gone | `request.city: removed` | `response.city: removed` |
| another type | `…: type string became int` | the same |
| optional became required | `request.city: became required` | fine |
| required became optional | fine | `response.city: became optional` |
| values that are gone | `request.city: no longer accepts X, Y` | fine |
| new values | fine | `response.city: can now be X, Y` |

- About enums: an empty set means "every value". So for a request, from every value to an enum: `request.size: no longer accepts every value`; for a response, from an enum to every value: `response.size: can now be every value`. The other directions are fine.
- The result is a list: first the request, then the response, the fields in alphabetical order, and for one field the texts in the order of the table. Values are sorted. With another type, there is only that one text for the field.
- `needsMajor(before, after)` is `true` when the list is not empty: then the change needs a new major version.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
