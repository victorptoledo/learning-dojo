import { Router } from "./http.ts";
import { toProblem } from "./problems.ts";
import type { Shortener } from "./shortener.ts";

/** The HTTP side of the url shortener. */
export function createApi(shortener: Shortener): Router {
  // TODO: add the four endpoints of the README.
  void shortener;
  return new Router().onError(toProblem);
}
