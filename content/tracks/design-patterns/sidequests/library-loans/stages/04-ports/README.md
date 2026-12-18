Connect the library to the outside through ports.

**`Isbn`**: `valid10`, `valid13` (dashes and spaces ignored), `toIsbn13(isbn10)` and
`toIsbn10(isbn13)` (empty for ISBN-13s that do not start with `978`, which have no ISBN-10). An
invalid input to a conversion is an `IllegalArgumentException`. ISBN-13 check digit: weights
1, 3, 1, 3, ... over the first 12 digits, then `(10 − sum mod 10) mod 10`. ISBN-10: weights 10
down to 2 over the first 9, then `(11 − sum mod 11) mod 11`, with 10 written `X`.

**Ports** (interfaces you write): `Catalog` with the record `Catalog.Entry(isbn13, title,
author, priceCents)` and `Optional<Entry> byIsbn(String isbn13)`; `LoanStore` with
`openLoans(member)`, `nextId()` and `save(loan)`; `Notifier` with `send(member, message)`.

**`SupplierCatalog(Function<String, Map<String, String>> legacyLookupByIsbn10)`** is the
adapter, and the **anti-corruption layer**: the supplier knows books by ISBN-10 and answers
records like `{"TITEL": "Data Structures", "AUTOR": "Knuth, Donald", "PREIS": "12,50 EUR"}`.
`byIsbn` converts the ISBN, looks it up (`null` means unknown: empty), and translates: the
ISBN-13 without dashes, the title stripped (empty is an `IllegalStateException`), `Last, First`
becomes `First Last`, and the price, digits with an optional `,dd` and ` EUR`, becomes cents.
Another currency or an unreadable price is an `IllegalStateException`: nothing of the
supplier's model leaks past this class.

**`LendBook(catalog, loans, clock, notifier)`**, `lend(isbn13, member)`: an unknown book is an
`IllegalArgumentException`; a member with `MAX_OPEN_LOANS` (3) open loans (`"<member> already
has 3 books"`) or with an overdue one (use `LoanSpec.overdue`) gets an `IllegalStateException`;
otherwise save `Loan(nextId, isbn13, member, today + 21 days, false)`, notify the member with
`"<title>" is due back on <date>` (the title in double quotes) and return the loan.
