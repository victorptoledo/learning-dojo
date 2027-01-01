import type { IncomingHttpHeaders } from "node:http";
import { parseDocument, PreconditionFailed, PreconditionRequired, type Document, type DocumentStore } from "./documents.ts";
import { readJson, Router } from "./http.ts";
import { toProblem } from "./problems.ts";

const etagOf = ({ version }: Document) => `"${version}"`;
const tagsIn = (header: string) => header.match(/(?:W\/)?"[^"]*"|\*/g) ?? [];

/** The documents API with validators: 304 on reads, If-Match on writes. */
export function createApi(store: DocumentStore): Router {
  return new Router()
    .onError(toProblem)
    .on("GET", "/documents/:id", ({ params, headers }) => {
      const document = store.get(params.id);
      if (isCurrent(document, headers)) return { status: 304, headers: validators(document) };
      return { status: 200, headers: validators(document), body: document };
    })
    .on("POST", "/documents", (request) => {
      const document = store.create(parseDocument(readJson(request)));
      const headers = { Location: `/documents/${document.id}`, ...validators(document) };
      return { status: 201, headers, body: document };
    })
    .on("PUT", "/documents/:id", (request) => {
      const read = matching(store.get(request.params.id), request.headers);
      const changed = store.replace(read, parseDocument(readJson(request)));
      return { status: 200, headers: validators(changed), body: changed };
    })
    .on("DELETE", "/documents/:id", ({ params, headers }) => {
      store.delete(matching(store.get(params.id), headers));
      return { status: 204 };
    });
}

function validators(document: Document): Record<string, string> {
  return {
    ETag: etagOf(document),
    "Last-Modified": document.updatedAt.toUTCString(),
    "Cache-Control": "no-cache, private",
  };
}

/** True if the client already has this version of the document. */
function isCurrent(document: Document, headers: IncomingHttpHeaders): boolean {
  const noneMatch = headers["if-none-match"];
  if (noneMatch !== undefined) {
    return tagsIn(noneMatch).some((tag) => tag === "*" || tag.replace(/^W\//, "") === etagOf(document));
  }
  // Without the header, or with something that is not a date, this compares with NaN: false.
  return document.updatedAt.getTime() <= Date.parse(headers["if-modified-since"] ?? "");
}

/** The document, if it is the one the client read. A weak tag never matches. */
function matching(document: Document, headers: IncomingHttpHeaders): Document {
  const ifMatch = headers["if-match"];
  if (ifMatch === undefined) throw new PreconditionRequired();
  if (!tagsIn(ifMatch).some((tag) => tag === "*" || tag === etagOf(document))) {
    throw new PreconditionFailed(document.id);
  }
  return document;
}
