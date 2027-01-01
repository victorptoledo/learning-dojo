import { HttpError, readJson, Router, type ApiRequest, type Reply } from "./http.ts";
import { Idempotency } from "./idempotency.ts";
import { CardDeclined, parsePayment, parseRefund, type Gateway, type Ticker } from "./payments.ts";
import { problem, toProblem } from "./problems.ts";

/**
 * POST /payments and POST /refunds, both run through the idempotency layer. Written for you: the
 * work is in idempotency.ts.
 */
export function createApi(gateway: Gateway, ticker: Ticker): Router {
  const idempotency = new Idempotency(ticker);
  let nextPayment = 1;

  const once = <T extends object>({ method, url, headers }: ApiRequest, body: T, action: (body: T) => Promise<Reply>) => {
    const client = String(headers["x-api-key"] ?? "");
    if (client === "") throw new HttpError(401, "send your X-Api-Key");
    const key = headers["idempotency-key"]?.toString();
    return idempotency.execute(client, key, `${method} ${url.pathname}`, body, () => action(body));
  };

  return new Router()
    .onError(toProblem)
    .on("POST", "/payments", (request) =>
      once(request, parsePayment(readJson(request)), async (payment) => {
        try {
          const chargeId = await gateway.charge(payment);
          const id = `pay_${nextPayment++}`;
          return { status: 201, headers: { Location: `/payments/${id}` }, body: { id, ...payment, chargeId } };
        } catch (error) {
          if (error instanceof CardDeclined) return problem(402, "card-declined", "Card declined", error.message);
          throw error;
        }
      }),
    )
    .on("POST", "/refunds", (request) =>
      once(request, parseRefund(readJson(request)), async (refund) => {
        const id = await gateway.refund(refund);
        return { status: 201, body: { id, ...refund } };
      }),
    );
}
