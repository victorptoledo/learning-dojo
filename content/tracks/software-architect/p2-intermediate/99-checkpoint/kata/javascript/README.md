# Car Rental (TypeScript)

`rentals/` has two contexts. **Booking** decides whether a customer may rent a car and at what
price; **billing** charges them. Customers live in a legacy CRM (`legacy/crm.ts`, a library: do
not change it) that answers with records of strings:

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
| `rentals/booking/domain/customer.ts` | `Customer`: a readonly interface: `id`, `displayName`, `standing`, `creditLimitCents`, `business` |
| | `Standing`: the type `"good" \| "suspended" \| "closed"` |
| | the port `CustomerDirectory`: `find(customerId): Customer \| undefined` |
| `rentals/booking/acl/crmCustomerDirectory.ts` | `new CrmCustomerDirectory(crm)` implements the port: the **anti-corruption layer** |
| `rentals/billing/api/billing.ts` | `Billing`: `charge(request): ChargeReceipt`, `charges(): ChargeReceipt[]` |
| `rentals/billing/internal/billingService.ts` | `new BillingService()` implements `Billing` with the `Ledger` |
| `rentals/booking/domain/bookingService.ts` | `new BookingService(customers, billing)` with `book(bookingId, customerId, vehicle, days, dailyRateCents): Booking` |
| `rentals/app.ts` | `Rentals`, an interface with `booking` and `billing`, and `createRentals(crm): Rentals` |

The translation in the anti-corruption layer:

- no record (`fetchCustomer` returns `undefined`) is `undefined`;
- the display name: given names, then the family name, each word capitalised:
  `"HOPPER, GRACE BREWSTER"` becomes `"Grace Brewster Hopper"`, `"LOVELACE, ADA"` becomes
  `"Ada Lovelace"`;
- `STAT_CD` `A`, `S`, `X` are good, suspended, closed; any other code throws an `Error` (the
  CRM changed, and someone must look);
- `CRDT_LMT` becomes a number; `SEG` `"02"` is a business customer, anything else is not.

The booking rules, in order:

1. fewer than 1 day throws a `RangeError`; an unknown customer throws
   `RangeError("unknown customer <id>")`;
2. a customer who is not in good standing is refused:
   `BookingRefusedError("customer is suspended")` or `"customer is closed"`;
3. the price is days × daily rate, and business customers pay 90 % of it, rounded down to a
   whole cent;
4. a price above the credit limit is refused: `"over credit limit"`;
5. billing is charged with a `ChargeRequest` for the customer, with the booking id as
   reference, and the `Booking` keeps the receipt's charge id. Refused bookings charge nothing.

`Ledger`, `ChargeRequest`, `ChargeReceipt`, `Booking` and `BookingRefusedError` keep their
shape. Charges are numbered `CH-1`, `CH-2`, ...

## What the grading tests check

- The graph: only `rentals/booking/acl` (and `rentals/app.ts`) uses `legacy/`; `booking/domain`
  uses neither `booking/acl` nor anything of billing outside `billing/api`; billing uses
  nothing of booking.
- The translation, with a CRM the tests fill in, including names with several given names and
  an unknown status code.
- Every booking rule, and that refused bookings charge nothing.

The visible tests describe the target design, so they do not compile until it exists.
