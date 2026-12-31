# Coupon Codes

Practice for *Shipping Rules*. A shop has coupons, and every new kind made one method longer. Make each kind a **strategy**: a `Coupon` takes a price and gives the new one. It is a functional interface, so a lambda is a coupon.

**`Coupons`** has one factory method for each kind:

| Method | The new price |
| --- | --- |
| `percent(int percent)` | that part less. The discount is rounded **down** to whole cents: 10 % of 999 is 99 |
| `minus(long cents)` | less a fixed amount, never below `0` |
| `from(long minimum, Coupon coupon)` | the price of the other coupon when the price is at least the minimum, otherwise unchanged |
| `bestOf(List<Coupon> coupons)` | the lowest price that one of them gives. Without coupons, unchanged |

**`Coupons.parse(String code)`** turns the text on the paper into a coupon:

```text
P10        percent(10)
M500       minus(500)
F3000:P10  from(3000, percent(10))       the part after ":" can be any code
```

Everything else throws `IllegalArgumentException("unknown coupon: " + code)`, also `null`, a percent above 100 and `F3000:F2000:X`.

`bestOf` and `from` get other coupons and do not care which. This is why the shop never needs a "10 % from 30 euros" class.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
