import type { CustomerStore, NewCustomer } from "./customers.ts";
import { readJson, Router } from "./http.ts";
import { toProblem } from "./problems.ts";

/** The customers API. */
export function createApi(store: CustomerStore): Router {
  // TODO: this broke the clients of version 1. Give each version its own representation.
  return new Router()
    .onError(toProblem)
    .on("GET", "/customers/:id", ({ params }) => ({ status: 200, body: store.get(params.id) }))
    .on("POST", "/customers", (request) => {
      const customer = store.create(readJson(request) as NewCustomer);
      return { status: 201, headers: { Location: `/customers/${customer.id}` }, body: customer };
    });
}
