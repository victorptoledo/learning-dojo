import { LegacyPayClient } from "./legacyPayClient.ts";
import type { PaymentGateway } from "./paymentGateway.ts";
import { GatewayUnavailableError, type Payment, PaymentDeclinedError, type Receipt } from "./payments.ts";

/** Adapter: makes the 2011 SDK look like a PaymentGateway. The only class that knows it. */
export class LegacyPayAdapter implements PaymentGateway {
  private readonly client: LegacyPayClient;

  constructor(client: LegacyPayClient) {
    this.client = client;
  }

  charge(payment: Payment): Receipt {
    const amount = `${Math.trunc(payment.cents / 100)}.${String(payment.cents % 100).padStart(2, "0")}`;
    const status = this.client.submit(payment.account, amount, payment.currency);
    switch (status) {
      case LegacyPayClient.OK:
        return { reference: this.client.lastReference(), cents: payment.cents };
      case LegacyPayClient.DECLINED:
        throw new PaymentDeclinedError(`declined: ${payment.account}`);
      case LegacyPayClient.BUSY:
        throw new GatewayUnavailableError("provider busy");
      default:
        throw new GatewayUnavailableError(`unknown provider status ${status}`);
    }
  }
}
