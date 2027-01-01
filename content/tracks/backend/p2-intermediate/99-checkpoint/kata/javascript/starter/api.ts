import { Router } from "./http.ts";
import type { OrderService } from "./orderService.ts";
import { toProblem } from "./problems.ts";

/** POST /orders. */
export function createApi(orders: OrderService): Router {
  // TODO: add POST /orders.
  void orders;
  return new Router().onError(toProblem);
}
