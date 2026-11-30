import { LegacyPayClient } from "./legacyPayClient.ts";
import { GatewayUnavailableError, type Payment, PaymentDeclinedError, type Receipt } from "./payments.ts";

/**
 * Takes payments at checkout. It speaks the SDK's language directly, and retries and
 * counting are tangled into the same method, so none of it can be reused or reordered.
 */
export class CheckoutService {
  private readonly client: LegacyPayClient;
  private successCount = 0;
  private failureCount = 0;

  constructor(client: LegacyPayClient) {
    this.client = client;
  }

  pay(payment: Payment): Receipt {
    if (payment.cents <= 0) {
      throw new RangeError("amount must be positive");
    }
    const amount = `${Math.trunc(payment.cents / 100)}.${String(payment.cents % 100).padStart(2, "0")}`;
    for (let attempt = 1; attempt <= 3; attempt++) {
      const status = this.client.submit(payment.account, amount, payment.currency);
      if (status === LegacyPayClient.OK) {
        this.successCount++;
        return { reference: this.client.lastReference(), cents: payment.cents };
      }
      if (status === LegacyPayClient.DECLINED) {
        this.failureCount++;
        throw new PaymentDeclinedError(`declined: ${payment.account}`);
      }
    }
    this.failureCount++;
    throw new GatewayUnavailableError("provider busy");
  }

  successes(): number {
    return this.successCount;
  }

  failures(): number {
    return this.failureCount;
  }
}
