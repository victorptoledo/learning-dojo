import { parseDocument, type DocumentStore } from "./documents.ts";
import { readJson, Router } from "./http.ts";
import { toProblem } from "./problems.ts";

/** The documents API. */
export function createApi(store: DocumentStore): Router {
  // TODO: send validators, answer 304 to a client that is up to date, and change a document only
  // for a client that knows its current version.
  return new Router()
    .onError(toProblem)
    .on("GET", "/documents/:id", ({ params }) => ({ status: 200, body: store.get(params.id) }))
    .on("POST", "/documents", (request) => {
      const document = store.create(parseDocument(readJson(request)));
      return { status: 201, headers: { Location: `/documents/${document.id}` }, body: document };
    })
    .on("PUT", "/documents/:id", (request) => {
      const changed = store.replace(store.get(request.params.id), parseDocument(readJson(request)));
      return { status: 200, body: changed };
    })
    .on("DELETE", "/documents/:id", ({ params }) => {
      store.delete(store.get(params.id));
      return { status: 204 };
    });
}
