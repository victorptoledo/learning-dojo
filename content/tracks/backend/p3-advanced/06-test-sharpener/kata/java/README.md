# Test Sharpener

`StandardPricing` is correct, and its test is not: one happy-path test that would still pass if
half the rules were broken. Your job is the **tests**. The grading tests run your
`PricingTest` against the real implementation, where every test must pass, and then against
**ten mutants**: copies of `StandardPricing` with one small bug each (a `>=` turned into `>`,
two steps swapped, a check removed). A mutant is **killed** when at least one of your tests
fails against it. Kill them all.

Rules:

- Keep your tests in `src/test/java/dojo/PricingTest.java` and get the implementation from
  `PricingFactory.create()` inside each test (the grader swaps it). Do not change the classes in
  `src/main`.
- Write normal JUnit tests: deterministic, independent and named after the rule they check.

## The rules to pin down

`total(lines, coupon, tier)` returns cents:

1. An empty cart, or a line whose quantity is not between **1 and 100**, is an
   `IllegalArgumentException`.
2. A line costs `unitCents × quantity`; a line with **10 or more** units gets **10 % off the line
   total**, rounded down (`lineTotal * 90 / 100`).
3. Coupon `SAVE5` takes **500** off when the subtotal is **at least 5 000**; `null` means no
   coupon; any other coupon is an `IllegalArgumentException`.
4. `GOLD` customers get **5 % off after the coupon**, rounded down.
5. When the amount so far is **below 3 000**, shipping of **499** is added.

Think in **boundaries** (9, 10 and 11 units; 4 999 and 5 000; 2 999 and 3 000), in **order of
steps** (a case where coupon-then-discount and discount-then-coupon differ), and in
**rounding** (a case where rounding the line and rounding each unit differ).

The grader has 12 tests: your tests pass on the real implementation, you wrote at least six of
them, and one test per mutant.
