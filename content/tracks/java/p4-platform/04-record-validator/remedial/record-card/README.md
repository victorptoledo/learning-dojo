# Record Card

Practice for *Record Validator*. Write `RecordCard.print(record)`: it prints any record as lines of text,
and annotations on the components change how each one looks.

```java
record Trip(@Label("City") String city, @Unit("km") int distance, @Hidden String notes, String guide) {}

RecordCard.print(new Trip("Porto", 313, "bring tea", null))
```

```text
City: Porto
distance: 313 km
guide: -
```

| Annotation | On | Effect |
| --- | --- | --- |
| `@Label("City")` | any component | The label to print. Without it, the label is the component's name |
| `@Unit("km")` | `int`, `long`, `double`, `Integer`, `Long` or `Double` | A space and the unit after the value |
| `@Hidden` | any component | The component is left out |

- One line for each component, in **declaration order**, joined by `"\n"`. A record without visible
  components gives `""`.
- A `null` value is printed as `-`, without a unit.
- `@Unit` on another type is a programming error: throw `IllegalStateException` with the message
  `Trip.city`, the record's simple name and the component, **also when the value is `null`** or the component
  is hidden.
- An accessor that throws a `RuntimeException` must come out as **that** exception, not wrapped by
  reflection.
- `print(null)` and an object that is not a record are an `IllegalArgumentException`.

The three annotations are written. They have `@Retention(RUNTIME)`, or reflection would not see them.

> [!TIP]
> `object.getClass().isRecord()`, `getRecordComponents()`, `component.getAnnotation(Label.class)`,
> `component.isAnnotationPresent(Hidden.class)`, `component.getType()` and
> `component.getAccessor().invoke(object)`. A record that is not public needs
> `accessor.setAccessible(true)`. The real exception is in `InvocationTargetException.getCause()`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
