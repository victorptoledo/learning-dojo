# Test Sharpener (Python)

The pricing code in `pricing.py` is correct, and its test is not: one happy-path test that
would still pass if half the rules were broken. Your job is the **tests**. The grading tests
run your `tests/test_pricing.py` against the real implementation, where every test must pass,
and then against **ten mutants**: copies of the pricing code with one small bug each (a `>=`
turned into `>`, two steps swapped, a check removed). A mutant is **killed** when at least one
of your tests fails against it. Kill them all.

Rules:

- Keep all your tests in `tests/test_pricing.py`, and import `total` from `pricing` (the grader
  puts a mutant in its place). Do not change the other files.
- Write normal pytest tests: deterministic, independent and named after the rule they check.
  `pytest.mark.parametrize` is welcome: each case counts as a test.

## The rules to pin down

`total(lines, coupon, tier)` returns cents:

1. An empty cart, or a line whose quantity is not between **1 and 100**, is a `ValueError`.
2. A line costs the unit price × the quantity; a line with **10 or more** units gets **10 % off
   the line total**, rounded down.
3. Coupon `SAVE5` takes **500** off when the subtotal is **at least 5 000**; `None` means no
   coupon; any other coupon is a `ValueError`.
4. `Tier.GOLD` customers get **5 % off after the coupon**, rounded down.
5. When the amount so far is **below 3 000**, shipping of **499** is added.

Think in **boundaries** (9, 10 and 11 units; 4 999 and 5 000; 2 999 and 3 000), in **order of
steps** (a case where coupon-then-discount and discount-then-coupon differ), and in
**rounding** (a case where rounding the line and rounding each unit differ).

The grader checks that your tests pass on the real implementation, that there are at least six
of them, and then has one test per mutant.
