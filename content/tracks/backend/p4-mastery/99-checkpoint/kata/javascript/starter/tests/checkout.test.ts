import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { CheckoutSaga } from "../checkoutSaga.ts";
import { FlagStore, SAGA_CHECKOUT } from "../flags.ts";
import { LegacyCheckout } from "../legacyCheckout.ts";
import { Orders } from "../orders.ts";
import { Rollout } from "../rollout.ts";
import { SagaStore } from "../sagas.ts";
import { FakeInventory, FakePayments, FakeShipping } from "../services.ts";
import { serve } from "./client.ts";

const book = { customerName: "Ada Lovelace", sku: "BOOK", quantity: 1, totalCents: 2500, address: "1 Main St" };

for (const [percent, path] of [[0, "legacy"], [100, "saga"]] as const) {
  test(`with the flag at ${percent}%, the path is ${path}`, async (t) => {
    const flags = new FlagStore();
    flags.set(SAGA_CHECKOUT, percent);
    const orders = new Orders();
    const saga = new CheckoutSaga(
      orders,
      new SagaStore(),
      new FakeInventory(),
      new FakePayments(),
      new FakeShipping(),
    );
    const send = await serve(t, createApi(new Rollout(flags), saga, new LegacyCheckout(orders), orders));
    const { status, json } = await send("POST", "/checkout", book, { "X-User": "ada" });
    assert.equal(status, 201);
    assert.deepEqual([json.status, json.path], ["CONFIRMED", path]);
  });
}
