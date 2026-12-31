import { CrmClient } from "../../../legacy/crm.ts";
import { Ledger } from "../../billing/internal/ledger.ts";
import { type Booking, BookingRefusedError } from "./booking.ts";

/** Takes bookings. It speaks the CRM's language and writes into billing's ledger. */
export class BookingService {
  readonly #crm: CrmClient;
  readonly #ledger: Ledger;

  constructor(crm: CrmClient, ledger: Ledger) {
    this.#crm = crm;
    this.#ledger = ledger;
  }

  book(bookingId: string, customerId: string, vehicle: string, days: number, dailyRateCents: number): Booking {
    if (days < 1) throw new RangeError(`bad number of days ${days}`);
    const record = this.#crm.fetchCustomer(customerId);
    if (!record) throw new RangeError(`unknown customer ${customerId}`);
    if (record["STAT_CD"] === "S") throw new BookingRefusedError("customer is suspended");
    if (record["STAT_CD"] === "X") throw new BookingRefusedError("customer is closed");
    let priceCents = days * dailyRateCents;
    if (record["SEG"] === "02") priceCents = Math.floor((priceCents * 9) / 10);
    if (priceCents > Number(record["CRDT_LMT"])) throw new BookingRefusedError("over credit limit");
    const chargeId = this.#ledger.post(customerId, bookingId, priceCents);
    return { bookingId, customerId, vehicle, days, priceCents, chargeId };
  }
}
