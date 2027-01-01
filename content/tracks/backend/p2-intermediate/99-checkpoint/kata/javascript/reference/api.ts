import { readJson, Router } from "./http.ts";
import { parseOrder } from "./orders.ts";
import type { OrderService } from "./orderService.ts";
import { toProblem } from "./problems.ts";

/** POST /orders. */
export function createApi(orders: OrderService): Router {
  return new Router().onError(toProblem).on("POST", "/orders", async (request) => {
    const { id } = await orders.place(parseOrder(readJson(request)));
    return { status: 201, body: { id } };
  });
}
