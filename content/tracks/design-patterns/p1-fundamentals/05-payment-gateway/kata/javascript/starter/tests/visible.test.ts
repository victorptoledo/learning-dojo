// These tests describe the design you are refactoring towards, so they do not type-check
// until PaymentGateway, LegacyPayAdapter and the decorators exist (see README.md).
import assert from "node:assert/strict";
import { test } from "node:test";
import { CheckoutService } from "../checkoutService.ts";
import { LegacyPayAdapter } from "../legacyPayAdapter.ts";
import { LegacyPayClient } from "../legacyPayClient.ts";
import { MeteredGateway } from "../meteredGateway.ts";
import type { PaymentGateway } from "../paymentGateway.ts";
import { PaymentDeclinedError } from "../payments.ts";
import { RetryingGateway } from "../retryingGateway.ts";

/** An SDK that answers with the given status codes, one per call, and records the amounts. */
class ScriptedClient extends LegacyPayClient {
  readonly amounts: string[] = [];
  private readonly statuses: number[];

  constructor(...statuses: number[]) {
    super();
    this.statuses = statuses;
  }

  override submit(account: string, amount: string, currencyCode: string): number {
    this.amounts.push(amount);
    super.submit(account, amount, currencyCode);
    return this.statuses.shift() ?? LegacyPayClient.OK;
  }
}

test("the adapter speaks the SDK language", () => {
  const client = new ScriptedClient();
  const gateway: PaymentGateway = new LegacyPayAdapter(client);
  assert.deepEqual(gateway.charge({ account: "acc-1", cents: 1205, currency: "EUR" }), { reference: "LP-1", cents: 1205 });
  assert.deepEqual(client.amounts, ["12.05"]);
});

test("busy providers are retried and counted", () => {
  const client = new ScriptedClient(LegacyPayClient.BUSY, LegacyPayClient.OK);
  const metered = new MeteredGateway(new RetryingGateway(new LegacyPayAdapter(client), 3));
  const checkout = new CheckoutService(metered);

  assert.equal(checkout.pay({ account: "acc-1", cents: 500, currency: "EUR" }).reference, "LP-2");
  assert.equal(metered.successes(), 1);
  assert.equal(metered.failures(), 0);
});

test("declined payments are not retried", () => {
  const client = new ScriptedClient(LegacyPayClient.DECLINED, LegacyPayClient.OK);
  const checkout = new CheckoutService(new RetryingGateway(new LegacyPayAdapter(client), 3));
  assert.throws(() => checkout.pay({ account: "acc-1", cents: 500, currency: "EUR" }), PaymentDeclinedError);
  assert.equal(client.amounts.length, 1);
});
