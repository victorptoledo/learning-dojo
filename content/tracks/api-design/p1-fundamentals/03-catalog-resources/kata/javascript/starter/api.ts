import { isProductRequest, type ProductStore } from "./catalog.ts";
import { readJson, Router, type ApiRequest } from "./http.ts";

/** The catalog as it was first written: one POST per action, and always 200 OK. */
export function createApi(store: ProductStore): Router {
  // TODO: replace these endpoints with the resources of the README.
  const idOf = (request: ApiRequest) => (readJson(request) as { id: number }).id;
  const ok = (fields: object) => ({ status: 200, body: { ok: true, ...fields } });
  const failed = (error: string) => ({ status: 200, body: { ok: false, error } });
  return new Router()
    .on("POST", "/getProducts", () => ok({ products: store.all() }))
    .on("POST", "/getProduct", (request) => {
      const product = store.find(idOf(request));
      return product ? ok({ product }) : failed("no such product");
    })
    .on("POST", "/createProduct", (request) => {
      const body = readJson(request);
      return isProductRequest(body) ? ok({ product: store.create(body) }) : failed("invalid product");
    })
    .on("POST", "/deleteProduct", (request) => (store.delete(idOf(request)) ? ok({}) : failed("no such product")));
}
