# Fuel Log

Practice for *Shopping Cart*. Write two dataclasses in `fuel.py`. Amounts are `Decimal`, never
`float`.

`Refill(station, litres, price)` is an **immutable** value (`frozen=True`); `price` is the price
of one litre. When it is created:

- `station` loses the spaces around it; a blank station raises `ValueError`;
- `litres` and `price` may be given as a `Decimal`, a `str` or an `int`, and are stored as
  `Decimal`. A `float` raises `TypeError`, and a value that is not above zero raises
  `ValueError`. (The tests always give text that is a number.)

Its `cost` property is litres times price, rounded to two places with `ROUND_HALF_UP`.

`FuelLog()` starts empty, and two logs never share their refills:

| Member | Behaviour |
| --- | --- |
| `refills` | The list of refills, in the order they were added |
| `add(refill)` | Appends a refill |
| `total_cost` | A property: the sum of the costs, `Decimal("0.00")` when empty |
| `len(log)` | The number of refills |
| `station in log` | Whether any refill was made at that station |

```python
log = FuelLog()
log.add(Refill(" Shell ", "10", "1.859"))
log.add(Refill("Repsol", 2, "1.50"))
log.total_cost     # Decimal('21.59')
"Shell" in log     # True
```

Tools: `@dataclass(frozen=True)`, `__post_init__` with `object.__setattr__`,
`field(default_factory=list)`, `Decimal.quantize`, `@property`, `__len__`, `__contains__`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
