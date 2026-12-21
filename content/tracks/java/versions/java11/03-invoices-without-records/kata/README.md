# Invoices Without Records

A billing service runs on **Java 11**: the kata's `pom.xml` sets `maven.compiler.release` to 11
and the dojo compiles `src/main` with `--release 11`. So records, switch expressions, text
blocks, `instanceof` patterns, `String.formatted` and `Stream.toList` are not available. (The
tests use JUnit 6, which needs Java 17, so they are compiled separately.) `Status` is written.

1. `Money(cents, currency)`, a value: amounts in cents (may be negative, for credits) and a
   currency of three capital letters. A `null` currency throws `NullPointerException`; any other
   bad currency throws `IllegalArgumentException`. Write `cents()`, `currency()`,
   `plus(other)` (a different currency throws `IllegalArgumentException`), and `equals`,
   `hashCode` and `toString` as a record would: `Money[cents=1250, currency=EUR]`.
2. `Invoices.label(status)`: `DRAFT` is `"Draft"`, `SENT` is `"Sent, awaiting payment"`, `PAID`
   is `"Paid"`, `VOID` is `"Void"`.
3. `Invoices.total(items)`: the sum. An empty list or mixed currencies throw
   `IllegalArgumentException`.
4. `Invoices.render(customer, items, status)`: every line ends with `\n`; amounts have two
   decimals and a `-` when negative.

```
Invoice for ACME
Status: Sent, awaiting payment
  1. 12.50 EUR
  2. -3.05 EUR
Total: 9.45 EUR
```
