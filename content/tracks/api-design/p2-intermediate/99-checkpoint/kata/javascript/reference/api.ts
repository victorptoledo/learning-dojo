import type { Customer, CustomerStore } from "./customers.ts";
import { readJson, Router, type ApiRequest, type Reply } from "./http.ts";
import { toProblem } from "./problems.ts";
import * as v1 from "./v1.ts";
import * as v2 from "./v2.ts";

/** The customers API, in two versions: the same customers in two representations. */
export function createApi(store: CustomerStore): Router {
  return new Router()
    .onError(toProblem)
    .on("GET", "/customers/:id", (request) => read(request, v1.represent(store.get(request.params.id))))
    .on("POST", "/customers", (request) => {
      const customer = store.create(v1.parseSignup(readJson(request)));
      return created("/customers", customer, v1.represent(customer));
    })
    .on("GET", "/v2/customers/:id", (request) => read(request, v2.represent(store.get(request.params.id))))
    .on("POST", "/v2/customers", (request) => {
      const customer = store.create(v2.parseSignup(readJson(request)));
      return created("/v2/customers", customer, v2.represent(customer));
    });
}

/** The representation, or a 304 when the client already has it. */
function read(request: ApiRequest, { headers, body }: v1.Representation | v2.Representation): Reply {
  const known = (request.headers["if-none-match"] ?? "").split(",").map((tag) => tag.trim().replace(/^W\//, ""));
  if (known.includes(headers.ETag) || known.includes("*")) return { status: 304, headers };
  return { status: 200, headers, body };
}

function created(path: string, { id }: Customer, { headers, body }: v1.Representation | v2.Representation): Reply {
  return { status: 201, headers: { ...headers, Location: `${path}/${id}` }, body };
}
