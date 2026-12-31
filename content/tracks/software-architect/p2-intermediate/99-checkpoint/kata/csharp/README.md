# Car Rental (C#)

`Dojo.Rentals` has two contexts. **Booking** decides whether a customer may rent a car and at
what price; **billing** charges them. Customers live in a legacy CRM (`Dojo.Legacy.Crm`, a
library: do not change it) that answers with dictionaries of strings:

| CRM key | Example | Meaning |
| --- | --- | --- |
| `CUST_NM` | `"HOPPER, GRACE BREWSTER"` | family name, comma, given names, in capitals |
| `STAT_CD` | `"A"`, `"S"`, `"X"` | active, suspended, closed |
| `CRDT_LMT` | `"000150000"` | credit limit in cents, zero-padded |
| `SEG` | `"01"`, `"02"` | retail, business |

Today `BookingService` reads those keys itself and posts directly to billing's private
`Ledger`. Fix both.

## The target design

| Where | What it holds |
| --- | --- |
| `Rentals/Booking/Domain` | `Customer`: a **record** `(string Id, string DisplayName, Standing Standing, long CreditLimitCents, bool Business)` |
| | `Standing`: an enum: `Good`, `Suspended`, `Closed` |
| | the port `ICustomerDirectory`: `Customer? Find(string customerId)` |
| `Rentals/Booking/Acl` | `CrmCustomerDirectory(CrmClient crm)` implements the port: the **anti-corruption layer** |
| `Rentals/Billing/Api` | `IBilling`: `ChargeReceipt Charge(ChargeRequest request)`, `IReadOnlyList<ChargeReceipt> Charges()` |
| `Rentals/Billing/Internal` | `BillingService()` implements `IBilling` with the `Ledger` |
| `Rentals/Booking/Domain` | `BookingService(ICustomerDirectory customers, IBilling billing)` with `Booking Book(bookingId, customerId, vehicle, days, dailyRateCents)` |
| `Rentals/App.cs` | `App`, a record `(BookingService Booking, IBilling Billing)`, with `static App Create(CrmClient crm)` |

The translation in the anti-corruption layer:

- no record (`FetchCustomer` returns `null`) is `null`;
- the display name: given names, then the family name, each word capitalised:
  `"HOPPER, GRACE BREWSTER"` becomes `"Grace Brewster Hopper"`, `"LOVELACE, ADA"` becomes
  `"Ada Lovelace"`;
- `STAT_CD` `A`, `S`, `X` are good, suspended, closed; any other code throws
  `InvalidOperationException` (the CRM changed, and someone must look);
- `CRDT_LMT` becomes a `long`; `SEG` `"02"` is a business customer, anything else is not.

The booking rules, in order:

1. fewer than 1 day throws an `ArgumentException`; an unknown customer throws
   `ArgumentException("unknown customer <id>")`;
2. a customer who is not in good standing is refused:
   `BookingRefusedException("customer is suspended")` or `"customer is closed"`;
3. the price is days × daily rate, and business customers pay 90 % of it, rounded down to a
   whole cent;
4. a price above the credit limit is refused: `"over credit limit"`;
5. billing is charged with a `ChargeRequest` for the customer, with the booking id as
   reference, and the `Booking` keeps the receipt's charge id. Refused bookings charge nothing.

`Ledger`, `ChargeRequest`, `ChargeReceipt`, `Booking` and `BookingRefusedException` keep their
shape. Charges are numbered `CH-1`, `CH-2`, ...

## What the grading tests check

- The graph: only `Booking.Acl` (and `App`) uses `Dojo.Legacy`; `Booking.Domain` uses neither
  `Booking.Acl` nor anything of billing outside `Billing.Api`; billing uses nothing of booking.
- The translation, with a CRM the tests fill in, including names with several given names and
  an unknown status code.
- Every booking rule, and that refused bookings charge nothing.

The visible tests describe the target design, so they do not compile until it exists.
