import { HttpError, readJson, Router } from "./http.ts";
import { parsePayment } from "./payments.ts";
import type { PaymentService } from "./paymentService.ts";
import { toProblem } from "./problems.ts";

/** POST /payments. */
export function createApi(payments: PaymentService): Router {
  return new Router().onError(toProblem).on("POST", "/payments", async (request) => {
    const key = String(request.headers["idempotency-key"] ?? "").trim();
    if (key === "") throw new HttpError(400, "send an Idempotency-Key");
    const { payment, replayed } = await payments.pay(key, parsePayment(readJson(request)));
    return {
      status: 201,
      headers: { Location: `/payments/${payment.id}`, "Idempotent-Replayed": String(replayed) },
      body: payment,
    };
  });
}
