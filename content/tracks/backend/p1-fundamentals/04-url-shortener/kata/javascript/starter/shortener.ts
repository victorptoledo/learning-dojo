import type { Link, NewLink } from "./links.ts";

/** The rules of short links, with the links in memory. */
export class Shortener {
  /** Stores a new link, with a random code when none is given. */
  create(request: NewLink): Link {
    throw new Error(`TODO: check the url and the code of ${request.url}, and store the link`);
  }

  /** Counts one click and returns the target url. */
  follow(code: string): string {
    throw new Error(`TODO: count a click on ${code} without losing any`);
  }

  find(code: string): Link {
    throw new Error(`TODO: the link ${code}, or LinkNotFound`);
  }

  /** The most clicked links first; ties by code. */
  top(limit: number): Link[] {
    throw new Error(`TODO: the first ${limit} links`);
  }
}
