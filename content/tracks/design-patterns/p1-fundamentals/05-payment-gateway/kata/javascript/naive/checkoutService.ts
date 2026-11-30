import { LegacyPayAdapter } from "./legacyPayAdapter.ts";
import type { LegacyPayClient } from "./legacyPayClient.ts";
import type { PaymentGateway } from "./paymentGateway.ts";
import type { Payment, Receipt } from "./payments.ts";
import { RetryingGateway } from "./retryingGateway.ts";

/**
 * Naive: checkout delegates to a gateway now, but it kept its old counter and a handy factory
 * that wires the SDK itself, so it still knows the provider. The structure tests must catch it.
 */
export class CheckoutService {
  private readonly gateway: PaymentGateway;
  private payments = 0;

  constructor(gateway: PaymentGateway) {
    this.gateway = gateway;
  }

  static fromClient(client: LegacyPayClient): CheckoutService {
    return new CheckoutService(new RetryingGateway(new LegacyPayAdapter(client), 3));
  }

  pay(payment: Payment): Receipt {
    if (payment.cents <= 0) {
      throw new RangeError("amount must be positive");
    }
    this.payments++;
    return this.gateway.charge(payment);
  }

  paymentsTaken(): number {
    return this.payments;
  }
}
