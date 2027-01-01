import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { FakeGateway } from "../gateway.ts";
import { PaymentService } from "../paymentService.ts";
import { PaymentStore } from "../paymentStore.ts";
import { serve } from "./client.ts";

test("a payment is created", async (t) => {
  const send = await serve(t, createApi(new PaymentService(new FakeGateway(), new PaymentStore())));
  const payment = { account: "acct-v", amountCents: 100 };
  const { status } = await send("POST", "/payments", payment, { "Idempotency-Key": "key-visible" });
  assert.equal(status, 201);
});
