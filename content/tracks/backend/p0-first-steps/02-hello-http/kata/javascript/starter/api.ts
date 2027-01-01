import type { ArticleStore } from "./articles.ts";
import { Router } from "./http.ts";

/** GET and PUT /articles/{id}, with the HTTP rules of the README. */
export function createApi(store: ArticleStore): Router {
  // TODO: add the routes: new Router().on("GET", "/articles/:id", ({ params, headers }) => ...)
  void store;
  return new Router();
}
