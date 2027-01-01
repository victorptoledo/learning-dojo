import { HttpError, readJson, Router } from "./http.ts";
import { parseNewLink } from "./links.ts";
import { toProblem } from "./problems.ts";
import type { Shortener } from "./shortener.ts";

/** The HTTP side of the url shortener. */
export function createApi(shortener: Shortener): Router {
  return new Router()
    .onError(toProblem)
    .on("POST", "/links", (request) => {
      const link = shortener.create(parseNewLink(readJson(request)));
      return { status: 201, headers: { Location: `/links/${link.code}` }, body: link };
    })
    .on("GET", "/links/top", ({ url }) => {
      const limit = Number(url.searchParams.get("limit") ?? 10);
      if (!Number.isInteger(limit) || limit < 1 || limit > 100) throw new HttpError(400, "limit must be 1 to 100");
      return { status: 200, body: shortener.top(limit) };
    })
    .on("GET", "/links/:code", ({ params }) => ({ status: 200, body: shortener.find(params.code) }))
    .on("GET", "/:code", ({ params }) => ({ status: 302, headers: { Location: shortener.follow(params.code) } }));
}
