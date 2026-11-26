import type { PaymentGateway } from "./paymentGateway.ts";
import type { Payment, Receipt } from "./payments.ts";

/** Takes payments at checkout through whatever gateway it is given. */
export class CheckoutService {
  private readonly gateway: PaymentGateway;

  constructor(gateway: PaymentGateway) {
    this.gateway = gateway;
  }

  pay(payment: Payment): Receipt {
    if (payment.cents <= 0) {
      throw new RangeError("amount must be positive");
    }
    return this.gateway.charge(payment);
  }
}
