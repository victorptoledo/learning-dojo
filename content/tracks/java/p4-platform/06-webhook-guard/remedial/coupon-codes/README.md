# Coupon Codes

Practice for *Webhook Guard*. A shop prints coupons such as `SPRING-20-7f3a9c01`: a name, a percentage and
a short signature, so that customers cannot invent their own.

## 1. `Coupon.parse(code)`: a regular expression

- The name has 3 to 10 capital letters.
- The percentage is 1 to 99, without zeros in front.
- The signature is 8 **lowercase** hexadecimal digits.

It returns an `Optional<Coupon>`, empty for anything else, `null` included. Use one precompiled `Pattern`
with named groups and `matches()`.

## 2. `CouponSigner`: an HMAC

- `issue(name, percent)`: the whole code. The signature is the first 8 hexadecimal digits of the
  HMAC-SHA256, with the secret as the key, of `NAME-PERCENT` in UTF-8.
- `check(code)`: the coupon when the code parses **and** its signature is right, compared with
  `MessageDigest.isEqual`; otherwise empty.

## 3. `CheckoutTest`: Mockito

`StandardCheckout` is given and correct. `pay(cents, code)` returns the price: with a valid coupon that nobody
has used, it takes the percentage off and marks the code as used; otherwise the price stays the same and
nothing is marked. `CouponChecker` and `UsedCoupons` are interfaces: **mock both**.

Write at least **three** tests in `src/test/java/dojo/CheckoutTest.java` (one is there as an example). Get
the checkout from `CheckoutFactory.create(...)`: the grader swaps in **three** copies with one bug each, and
each of them must make one of your tests fail.

> [!TIP]
> `(?<name>[A-Z]{3,10})` and `matcher.group("name")`; `Mac.getInstance("HmacSHA256")`,
> `new SecretKeySpec(secret, "HmacSHA256")` and `HexFormat.of().formatHex(bytes)`;
> `when(...).thenReturn(...)`, `verify(used).markUsed(...)` and `verify(used, never()).markUsed(...)`.

Save a file to run the checks. Passing gives practice XP; it does not change the kata.
