Write `SizeSmells`. A use such as `"Order.total"` belongs to the class before the last dot.

| Method | Does |
| --- | --- |
| `tcc(type)` | **tight class cohesion**: of all pairs of methods, the share that use at least one field of their own class in common; 1.0 with fewer than two methods |
| `atfd(type)` | **access to foreign data**: the number of distinct fields of other classes its methods use |
| `find(classes)` | the smells, class by class in order |

For each class, first one class smell, then each method's smells in method order:

| Smell | When | Detail |
| --- | --- | --- |
| `god-class` | WMC (sum of method complexities) ≥ 47 **and** ATFD > 5 **and** TCC < 1/3 | `WMC 48, ATFD 6, TCC 0.00` (two decimals, `Locale.ROOT`) |
| `large-class` | otherwise, more than 20 methods | `21 methods` |
| `long-method` (`Class.method`) | more than 30 lines | `41 lines` |
| `long-parameter-list` | more than 4 parameters | `6 parameters` |

> [!NOTE]
> The god-class rule is Lanza and Marinescu's detection strategy: no single number makes a god
> class, the combination does. A big class that is cohesive and minds its own data is just big.
