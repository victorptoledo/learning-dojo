import type { Billing } from "../../billing/api/billing.ts";
import { type Booking, BookingRefusedError } from "./booking.ts";
import type { CustomerDirectory } from "./customer.ts";

/** Takes bookings, in booking's own language. */
export class BookingService {
  readonly #customers: CustomerDirectory;
  readonly #billing: Billing;

  constructor(customers: CustomerDirectory, billing: Billing) {
    this.#customers = customers;
    this.#billing = billing;
  }

  book(bookingId: string, customerId: string, vehicle: string, days: number, dailyRateCents: number): Booking {
    if (days < 1) throw new RangeError(`bad number of days ${days}`);
    const customer = this.#customers.find(customerId);
    if (!customer) throw new RangeError(`unknown customer ${customerId}`);
    if (customer.standing !== "good") throw new BookingRefusedError(`customer is ${customer.standing}`);
    const fullPrice = days * dailyRateCents;
    const priceCents = customer.business ? Math.floor((fullPrice * 9) / 10) : fullPrice;
    if (priceCents > customer.creditLimitCents) throw new BookingRefusedError("over credit limit");
    const { chargeId } = this.#billing.charge({ customerId, reference: bookingId, amountCents: priceCents });
    return { bookingId, customerId, vehicle, days, priceCents, chargeId };
  }
}
