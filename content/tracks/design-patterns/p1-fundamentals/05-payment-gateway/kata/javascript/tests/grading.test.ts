import assert from "node:assert/strict";
import { test } from "node:test";
import { CheckoutService } from "../checkoutService.ts";
import { LegacyPayAdapter } from "../legacyPayAdapter.ts";
import { LegacyPayClient } from "../legacyPayClient.ts";
import { MeteredGateway } from "../meteredGateway.ts";
import type { PaymentGateway } from "../paymentGateway.ts";
import { GatewayUnavailableError, type Payment, PaymentDeclinedError, type Receipt } from "../payments.ts";
import { RetryingGateway } from "../retryingGateway.ts";
import { code } from "./support.ts";

const PAYMENT: Payment = { account: "acc-9", cents: 2599, currency: "EUR" };

/** The grader's own fake SDK: scripted status codes, recorded calls. */
class FakeSdk extends LegacyPayClient {
  readonly calls: string[] = [];
  private readonly statuses: number[];

  constructor(...statuses: number[]) {
    super();
    this.statuses = statuses;
  }

  override submit(account: string, amount: string, currencyCode: string): number {
    this.calls.push(`${account} ${amount} ${currencyCode}`);
    super.submit(account, amount, currencyCode);
    return this.statuses.shift() ?? LegacyPayClient.OK;
  }
}

const gatewayOf = (charge: (payment: Payment) => Receipt): PaymentGateway => ({ charge });
const { OK, DECLINED, BUSY } = LegacyPayClient;

test("the adapter translates amounts and status codes", () => {
  const sdk = new FakeSdk(OK, DECLINED, BUSY, OK);
  const adapter = new LegacyPayAdapter(sdk);
  assert.deepEqual(adapter.charge(PAYMENT), { reference: "LP-1", cents: 2599 });
  assert.throws(() => adapter.charge(PAYMENT), PaymentDeclinedError);
  assert.throws(() => adapter.charge(PAYMENT), GatewayUnavailableError);
  assert.deepEqual(adapter.charge({ account: "acc-2", cents: 7, currency: "USD" }), { reference: "LP-4", cents: 7 });
  adapter.charge({ account: "acc-3", cents: 100_000, currency: "GBP" });
  assert.deepEqual(sdk.calls, ["acc-9 25.99 EUR", "acc-9 25.99 EUR", "acc-9 25.99 EUR", "acc-2 0.07 USD", "acc-3 1000.00 GBP"]);
});

test("retrying stops at the first success or the last attempt", () => {
  const sdk = new FakeSdk(BUSY, BUSY, OK);
  assert.equal(new RetryingGateway(new LegacyPayAdapter(sdk), 3).charge(PAYMENT).reference, "LP-3");

  const alwaysBusy = new FakeSdk(BUSY, BUSY, BUSY, BUSY);
  assert.throws(() => new RetryingGateway(new LegacyPayAdapter(alwaysBusy), 2).charge(PAYMENT), GatewayUnavailableError);
  assert.equal(alwaysBusy.calls.length, 2);
  assert.throws(() => new RetryingGateway(gatewayOf(() => ({ reference: "x", cents: 1 })), 0), RangeError);
});

test("retrying never repeats a declined payment", () => {
  let calls = 0;
  const declining = gatewayOf(() => {
    calls++;
    throw new PaymentDeclinedError("no");
  });
  assert.throws(() => new RetryingGateway(declining, 5).charge(PAYMENT), PaymentDeclinedError);
  assert.equal(calls, 1);
});

test("decorators wrap any gateway and their order matters", () => {
  const outside = new MeteredGateway(new RetryingGateway(new LegacyPayAdapter(new FakeSdk(BUSY, BUSY, OK)), 3));
  outside.charge(PAYMENT);
  assert.deepEqual([outside.successes(), outside.failures()], [1, 0], "metering outside the retries counts payments");

  const inside = new MeteredGateway(new LegacyPayAdapter(new FakeSdk(BUSY, BUSY, OK)));
  new RetryingGateway(inside, 3).charge(PAYMENT);
  assert.deepEqual([inside.successes(), inside.failures()], [1, 2], "metering inside the retries counts attempts");
});

test("the metered gateway rethrows what it counts", () => {
  const boom = new PaymentDeclinedError("declined");
  const metered = new MeteredGateway(gatewayOf(() => {
    throw boom;
  }));
  assert.throws(() => metered.charge(PAYMENT), (error) => error === boom);
  assert.equal(metered.failures(), 1);
});

test("checkout validates and delegates", () => {
  const seen: Payment[] = [];
  const checkout = new CheckoutService(gatewayOf((payment) => {
    seen.push(payment);
    return { reference: "R-1", cents: payment.cents };
  }));
  assert.deepEqual(checkout.pay(PAYMENT), { reference: "R-1", cents: 2599 });
  assert.throws(() => checkout.pay({ account: "acc", cents: 0, currency: "EUR" }), RangeError);
  assert.deepEqual(seen, [PAYMENT]);
});

test("structure: only the adapter knows the SDK", () => {
  assert.match(code("paymentGateway.ts"), /interface\s+PaymentGateway\b/, "PaymentGateway must be an interface");
  const decorators: [string, string][] = [["legacyPayAdapter.ts", "LegacyPayAdapter"], ["retryingGateway.ts", "RetryingGateway"], ["meteredGateway.ts", "MeteredGateway"]];
  for (const [file, name] of decorators) {
    assert.match(code(file), new RegExp(`class\\s+${name}\\s+implements\\s+PaymentGateway\\b`), `${name} must implement PaymentGateway`);
  }
  const gateway = gatewayOf(() => ({ reference: "x", cents: 1 }));
  const held = Object.values(new CheckoutService(gateway));
  assert.ok(held.length === 1 && held[0] === gateway, "CheckoutService should hold only the PaymentGateway it is given");
  for (const file of ["checkoutService.ts", "retryingGateway.ts", "meteredGateway.ts"]) {
    assert.ok(!code(file).includes("LegacyPayClient"), `${file} must not know the SDK: that is the adapter's job`);
  }
  assert.ok(Object.values(new RetryingGateway(gateway, 2)).includes(gateway), "RetryingGateway should wrap a PaymentGateway");
  assert.ok(Object.values(new MeteredGateway(gateway)).includes(gateway), "MeteredGateway should wrap a PaymentGateway");
});
