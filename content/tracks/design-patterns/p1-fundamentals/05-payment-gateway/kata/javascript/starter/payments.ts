/** A payment to take: the customer's account, the amount in cents and the ISO currency. */
export interface Payment {
  readonly account: string;
  readonly cents: number;
  readonly currency: string;
}

/** Proof of an accepted payment: the provider's reference and the amount in cents. */
export interface Receipt {
  readonly reference: string;
  readonly cents: number;
}

/** The provider refused the payment. Trying again will not help. */
export class PaymentDeclinedError extends Error {
  override name = "PaymentDeclinedError";
}

/** The provider could not take the payment right now. Trying again may work. */
export class GatewayUnavailableError extends Error {
  override name = "GatewayUnavailableError";
}
