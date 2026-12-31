import type { Request, Response } from "./messages.ts";

/** An in-memory articles API that answers with the right status codes; see the README. */
export class ArticlesApi {
  /** Stores an article directly, as version 1, for tests and seed data. */
  seed(id: number, title: string): void {
    throw new Error("todo ");
  }

  handle(request: Request): Response {
    throw new Error("todo follow the table of the README from top to bottom");
  }
}
