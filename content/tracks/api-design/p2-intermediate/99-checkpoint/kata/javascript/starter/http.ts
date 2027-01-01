/** A small router on `node:http`. Written for you: a handler takes a request and returns a reply. */
import { createServer, type IncomingHttpHeaders, type Server } from "node:http";

/** The names in a path: `ParamName<"/users/:id">` is `"id"`. */
type ParamName<Path extends string> = Path extends `${string}:${infer Name}/${infer Rest}`
  ? Name | ParamName<Rest>
  : Path extends `${string}:${infer Name}`
    ? Name
    : never;

export interface ApiRequest<Path extends string = string> {
  readonly method: string;
  /** The absolute URL: `url.pathname`, `url.searchParams`. */
  readonly url: URL;
  readonly params: Readonly<Record<ParamName<Path>, string>>;
  /** Header names are in lower case. */
  readonly headers: IncomingHttpHeaders;
  readonly body: string;
}

/** A string body is sent as it is, no body when undefined, and anything else as JSON. */
export interface Reply {
  readonly status: number;
  readonly headers?: Readonly<Record<string, string>>;
  readonly body?: unknown;
}

export type Handler<Path extends string = string> = (request: ApiRequest<Path>) => Reply | Promise<Reply>;
export type ErrorHandler = (error: unknown, request: ApiRequest) => Reply;

/** What the router throws: 404 (no such path), 405 (with Allow) and 400 (malformed JSON). */
export class HttpError extends Error {
  readonly status: number;
  readonly headers: Readonly<Record<string, string>>;

  constructor(status: number, message: string, headers: Readonly<Record<string, string>> = {}) {
    super(message);
    this.status = status;
    this.headers = headers;
  }
}

/** The body as JSON, or an `HttpError` 400. */
export function readJson(request: { readonly body: string }): unknown {
  try {
    return JSON.parse(request.body);
  } catch {
    throw new HttpError(400, "the body is not valid JSON");
  }
}

interface Route {
  readonly method: string;
  readonly path: RegExp;
  readonly handler: Handler;
}

export class Router {
  readonly #routes: Route[] = [];
  #errorHandler: ErrorHandler = (error) =>
    error instanceof HttpError
      ? { status: error.status, headers: error.headers, body: { error: error.message } }
      : { status: 500, body: { error: "internal error" } };

  /** Adds a route; the first one that matches answers. `GET` also answers `HEAD`. */
  on<Path extends string>(method: string, path: Path, handler: Handler<Path>): this {
    const pattern = new RegExp(`^${path.replace(/:(\w+)/g, "(?<$1>[^/]+)")}$`);
    this.#routes.push({ method, path: pattern, handler: handler as Handler });
    return this;
  }

  /** Decides the reply for everything a handler or the router throws. */
  onError(handler: ErrorHandler): this {
    this.#errorHandler = handler;
    return this;
  }

  async handle(request: ApiRequest): Promise<Reply> {
    try {
      const matching = this.#routes.filter(({ path }) => path.test(request.url.pathname));
      if (matching.length === 0) throw new HttpError(404, `no resource at ${request.url.pathname}`);
      const method = request.method === "HEAD" ? "GET" : request.method;
      const route = matching.find((candidate) => candidate.method === method);
      if (!route) {
        const allow = [...new Set(matching.map((candidate) => candidate.method))].join(", ");
        throw new HttpError(405, `${request.method} is not supported here`, { Allow: allow });
      }
      const groups = route.path.exec(request.url.pathname)?.groups ?? {};
      const params = Object.fromEntries(Object.entries(groups).map(([name, value]) => [name, decodeURIComponent(value)]));
      return await route.handler({ ...request, params });
    } catch (error) {
      return this.#errorHandler(error, request);
    }
  }

  server(): Server {
    return createServer(async (incoming, response) => {
      let body = "";
      incoming.setEncoding("utf8");
      for await (const chunk of incoming) body += chunk;
      const reply = await this.handle({
        method: incoming.method ?? "GET",
        url: new URL(incoming.url ?? "/", `http://${incoming.headers.host}`),
        params: {},
        headers: incoming.headers,
        body,
      });
      const isText = typeof reply.body === "string" || reply.body === undefined;
      const headers = isText ? reply.headers : { "Content-Type": "application/json", ...reply.headers };
      response.writeHead(reply.status, headers);
      response.end(isText ? reply.body : JSON.stringify(reply.body));
    });
  }
}
