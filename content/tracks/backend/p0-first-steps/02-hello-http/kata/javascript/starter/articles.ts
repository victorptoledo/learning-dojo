import { HttpError } from "./http.ts";

/** An article; `version` grows by one on every change. */
export interface Article {
  readonly id: number;
  readonly title: string;
  readonly body: string;
  readonly version: number;
}

/** What a client sends to change an article. */
export type ArticleUpdate = Pick<Article, "title" | "body">;

/** Checks the JSON of an update, or throws an `HttpError` 400. */
export function parseUpdate(value: unknown): ArticleUpdate {
  const { title, body } = (value ?? {}) as Partial<Record<keyof ArticleUpdate, unknown>>;
  if (typeof title !== "string" || typeof body !== "string") throw new HttpError(400, "send a title and a body");
  return { title, body };
}

/** Two articles to start with, kept in memory. Written for you. */
export class ArticleStore {
  readonly #articles = new Map<number, Article>([
    [1, { id: 1, title: "Hello, HTTP", body: "Methods, status codes and headers.", version: 1 }],
    [2, { id: 2, title: "Caching", body: "ETag and Cache-Control.", version: 1 }],
  ]);

  find(id: number): Article | undefined {
    return this.#articles.get(id);
  }

  /** Saves a new version of the article and returns it. */
  update({ id, version }: Article, { title, body }: ArticleUpdate): Article {
    const changed = { id, title, body, version: version + 1 };
    this.#articles.set(id, changed);
    return changed;
  }
}
