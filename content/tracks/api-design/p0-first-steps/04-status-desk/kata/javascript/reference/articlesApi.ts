import { response, type Method, type Request, type Response } from "./messages.ts";
import { isSafe } from "./methods.ts";

interface Article {
  readonly title: string;
  readonly version: number;
}

const COLLECTION_METHODS: readonly Method[] = ["GET", "HEAD", "POST", "OPTIONS"];
const ITEM_METHODS: readonly Method[] = ["GET", "HEAD", "PUT", "PATCH", "DELETE", "OPTIONS"];

/** An in-memory articles API that answers with the right status codes; see the README. */
export class ArticlesApi {
  readonly #articles = new Map<number, Article>();
  #nextId = 1;

  /** Stores an article directly, as version 1, for tests and seed data. */
  seed(id: number, title: string): void {
    this.#store(id, { title, version: 1 });
  }

  handle(request: Request): Response {
    const { method, path, token } = request;
    const id = /^\/articles\/([1-9]\d{0,14})$/.exec(path)?.[1];
    if (id === undefined && path !== "/articles") return response(404);
    if (token !== "reader" && token !== "writer") return response(401, { "WWW-Authenticate": "Bearer" });
    const methods = id === undefined ? COLLECTION_METHODS : ITEM_METHODS;
    const allow = { Allow: methods.join(", ") };
    if (!methods.includes(method)) return response(405, allow);
    if (method === "OPTIONS") return response(204, allow);
    if (!isSafe(method) && token !== "writer") return response(403);
    if (id !== undefined) return this.#item(request, Number(id));
    if (method === "POST") return this.#write(this.#nextId, request.body);
    const ids = [...this.#articles.keys()].sort((a, b) => a - b);
    return response(200, {}, method === "HEAD" ? "" : ids.join(","));
  }

  #item({ method, ifMatch, body }: Request, id: number): Response {
    const article = this.#articles.get(id);
    if (!article && method !== "PUT") return response(404);
    if (ifMatch !== undefined && (!article || ifMatch !== etagOf(article))) return response(412);
    if (!article || method === "PUT" || method === "PATCH") return this.#write(id, body);
    if (method === "DELETE") {
      this.#articles.delete(id);
      return response(204);
    }
    return response(200, { ETag: etagOf(article) }, method === "HEAD" ? "" : article.title);
  }

  /** Creates or replaces an article: 201 or 200. */
  #write(id: number, body = ""): Response {
    const title = body.trim();
    if (title === "" || title.length > 80) return response(422);
    if (this.#isTaken(title, id)) return response(409);
    const old = this.#articles.get(id);
    const article = { title, version: (old?.version ?? 0) + 1 };
    this.#store(id, article);
    const headers = { ETag: etagOf(article) };
    return old ? response(200, headers, title) : response(201, { ...headers, Location: `/articles/${id}` }, title);
  }

  #store(id: number, article: Article): void {
    this.#articles.set(id, article);
    this.#nextId = Math.max(this.#nextId, id + 1);
  }

  #isTaken(title: string, byOtherThan: number): boolean {
    return [...this.#articles].some(
      ([id, article]) => id !== byOtherThan && article.title.toLowerCase() === title.toLowerCase(),
    );
  }
}

function etagOf(article: Article): string {
  return `"v${article.version}"`;
}
