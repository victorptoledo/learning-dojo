# Car Rental (Go)

`dojo/rentals` has two contexts. **Booking** decides whether a customer may rent a car and at
what price; **billing** charges them. Customers live in a legacy CRM (`dojo/legacy/crm`, a
library: do not change it) that answers with maps of strings:

| CRM key | Example | Meaning |
| --- | --- | --- |
| `CUST_NM` | `"HOPPER, GRACE BREWSTER"` | family name, comma, given names, in capitals |
| `STAT_CD` | `"A"`, `"S"`, `"X"` | active, suspended, closed |
| `CRDT_LMT` | `"000150000"` | credit limit in cents, zero-padded |
| `SEG` | `"01"`, `"02"` | retail, business |

Today `booking.Service` reads those keys itself and posts directly to billing's private
`ledger.Ledger`. Fix both.

## The target design

| Where | What it holds |
| --- | --- |
| `rentals/booking` | `Customer`: a struct: `ID`, `DisplayName`, `Standing`, `CreditLimitCents`, `Business` |
| | `Standing`: a type with the constants `Good`, `Suspended`, `Closed` |
| | the port `Directory`: `Find(customerID string) (Customer, error)`, with the error `ErrUnknownCustomer` when there is none |
| `rentals/booking/acl` | `NewDirectory(client)` provides the port: the **anti-corruption layer** |
| `rentals/billing` | the interface `Billing`: `Charge(ChargeRequest) ChargeReceipt`, `Charges() []ChargeReceipt` |
| `rentals/billing/charging` | `NewService()` provides `Billing` with the ledger |
| `rentals/booking` | `NewService(customers, billing)` with `Book(bookingID, customerID, vehicle string, days int, dailyRateCents int64) (Booking, error)` |
| `rentals/rentals.go` | `Rentals`, a struct with `Booking` and `Billing`, and `New(client) *Rentals` |

The translation in the anti-corruption layer:

- no record (`FetchCustomer` returns `false`) is `booking.ErrUnknownCustomer`;
- the display name: given names, then the family name, each word capitalised:
  `"HOPPER, GRACE BREWSTER"` becomes `"Grace Brewster Hopper"`, `"LOVELACE, ADA"` becomes
  `"Ada Lovelace"`;
- `STAT_CD` `A`, `S`, `X` are good, suspended, closed; any other code is another error (the CRM
  changed, and someone must look);
- `CRDT_LMT` becomes an `int64`; `SEG` `"02"` is a business customer, anything else is not.

The booking rules, in order:

1. fewer than 1 day is an error; an unknown customer is an error that wraps
   `ErrUnknownCustomer`;
2. a customer who is not in good standing is refused:
   `RefusedError{Reason: "customer is suspended"}` or `"customer is closed"`;
3. the price is days × daily rate, and business customers pay 90 % of it, rounded down to a
   whole cent;
4. a price above the credit limit is refused: `"over credit limit"`;
5. billing is charged with a `ChargeRequest` for the customer, with the booking id as
   reference, and the `Booking` keeps the receipt's charge id. Refused bookings charge nothing.

The ledger, `ChargeRequest`, `ChargeReceipt`, `Booking` and `RefusedError` keep their shape.
Charges are numbered `CH-1`, `CH-2`, ...

## What the grading tests check

- The graph: only `rentals/booking/acl` (and the root package `rentals`) imports `legacy/crm`;
  `rentals/booking` imports neither its `acl` nor any package below `rentals/billing`; billing
  uses nothing of booking.
- The translation, with a CRM the tests fill in, including names with several given names and
  an unknown status code.
- Every booking rule, and that refused bookings charge nothing.

The visible tests describe the target design, so they do not compile until it exists.
