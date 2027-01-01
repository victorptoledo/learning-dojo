/** A port: billing announces a paid invoice without knowing who listens. */
export interface PaymentListener {
  invoicePaid(orderId: string): void;
}
