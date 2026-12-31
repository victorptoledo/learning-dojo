# Hotel Dates

Practice for *Validated Sign-up*. `@NotNull` and `@Min` look at one field. "The last day comes after the first day" needs **two**, so you write a constraint of your own and put it on
the whole record. The controller and the error answers (`ApiErrors`) are done.

1. **`StayRequest`**: `guest` is not blank, `from` and `to` are not null, and the record has the annotation `@OrderedDates`.
2. **`OrderedDatesValidator`**, a `ConstraintValidator<OrderedDates, StayRequest>`:
   - valid when `to` is after `from`. The same day is not valid: a stay has at least one night;
   - valid when one of the dates is `null`. That is the job of `@NotNull`, and one mistake should give one message;
   - the error belongs to the field `to`, not to the record, so that a form can show it in the right place:

```java
context.disableDefaultConstraintViolation();
context.buildConstraintViolationWithTemplate(context.getDefaultConstraintMessageTemplate())
        .addPropertyNode("to")
        .addConstraintViolation();
```

`POST /stays` answers `201` with the nights, or `400` with the errors by field:

```json
{"guest": "Ada", "from": "2030-05-03", "to": "2030-05-01"}  →  400  {"errors": {"to": "must be after the first day"}}
```

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
