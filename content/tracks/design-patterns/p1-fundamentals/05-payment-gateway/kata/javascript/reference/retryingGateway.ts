import type { PaymentGateway } from "./paymentGateway.ts";
import { GatewayUnavailableError, type Payment, type Receipt } from "./payments.ts";

/** Decorator: tries again when the provider is unavailable, never when it declines. */
export class RetryingGateway implements PaymentGateway {
  private readonly inner: PaymentGateway;
  private readonly maxAttempts: number;

  constructor(inner: PaymentGateway, maxAttempts: number) {
    if (maxAttempts < 1) {
      throw new RangeError("at least one attempt");
    }
    this.inner = inner;
    this.maxAttempts = maxAttempts;
  }

  charge(payment: Payment): Receipt {
    for (let attempt = 1; ; attempt++) {
      try {
        return this.inner.charge(payment);
      } catch (error) {
        if (!(error instanceof GatewayUnavailableError) || attempt === this.maxAttempts) {
          throw error;
        }
      }
    }
  }
}
