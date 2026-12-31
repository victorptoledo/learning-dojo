import { isProductRequest, type Product, type ProductStore } from "./catalog.ts";
import { readJson, Router, type Reply } from "./http.ts";

const INVALID: Reply = { status: 400, body: { error: "invalid product" } };
const NOT_FOUND: Reply = { status: 404, body: { error: "no such product" } };

/** The catalog as resources: the collection /products and one /products/{id} per product. */
export function createApi(store: ProductStore): Router {
  return new Router()
    .on("GET", "/products", ({ url }) => {
      const category = url.searchParams.get("category");
      return { status: 200, body: category === null ? store.all() : store.inCategory(category) };
    })
    .on("GET", "/products/:id", ({ params }) => found(store.find(Number(params.id))))
    .on("POST", "/products", (request) => {
      const body = readJson(request);
      if (!isProductRequest(body)) return INVALID;
      const product = store.create(body);
      const location = new URL(`/products/${product.id}`, request.url);
      return { status: 201, headers: { Location: location.href }, body: product };
    })
    .on("DELETE", "/products/:id", ({ params }) =>
      store.delete(Number(params.id)) ? { status: 204 } : NOT_FOUND,
    )
    .on("PUT", "/products/:id", (request) => {
      const body = readJson(request);
      return isProductRequest(body) ? found(store.replace(Number(request.params.id), body)) : INVALID;
    });
}

function found(product: Product | undefined): Reply {
  return product ? { status: 200, body: product } : NOT_FOUND;
}
