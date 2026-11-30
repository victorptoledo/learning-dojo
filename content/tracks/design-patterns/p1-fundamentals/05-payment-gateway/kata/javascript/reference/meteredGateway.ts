import type { PaymentGateway } from "./paymentGateway.ts";
import type { Payment, Receipt } from "./payments.ts";

/** Decorator: counts the calls that succeed and the calls that fail, and changes nothing else. */
export class MeteredGateway implements PaymentGateway {
  private readonly inner: PaymentGateway;
  private successCount = 0;
  private failureCount = 0;

  constructor(inner: PaymentGateway) {
    this.inner = inner;
  }

  charge(payment: Payment): Receipt {
    try {
      const receipt = this.inner.charge(payment);
      this.successCount++;
      return receipt;
    } catch (error) {
      this.failureCount++;
      throw error;
    }
  }

  successes(): number {
    return this.successCount;
  }

  failures(): number {
    return this.failureCount;
  }
}
