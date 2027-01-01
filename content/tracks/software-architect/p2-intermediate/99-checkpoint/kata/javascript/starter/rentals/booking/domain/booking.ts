/** Do not change it. */
export interface Booking {
  readonly bookingId: string;
  readonly customerId: string;
  readonly vehicle: string;
  readonly days: number;
  readonly priceCents: number;
  readonly chargeId: string;
}

/** The customer may not make this booking. The message says why. */
export class BookingRefusedError extends Error {
  constructor(reason: string) {
    super(reason);
    this.name = "BookingRefusedError";
  }
}
