import type { Payment, Receipt } from "./payments.ts";

/**
 * What checkout needs from a payment provider, in our own terms. Throws a
 * PaymentDeclinedError or a GatewayUnavailableError.
 */
export interface PaymentGateway {
  charge(payment: Payment): Receipt;
}
