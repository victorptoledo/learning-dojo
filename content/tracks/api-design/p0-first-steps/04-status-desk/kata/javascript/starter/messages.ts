export type Method = "GET" | "HEAD" | "OPTIONS" | "POST" | "PUT" | "PATCH" | "DELETE";

/** `token` is the bearer token, `body` the article's title and `ifMatch` the If-Match header. */
export interface Request {
  readonly method: Method;
  readonly path: string;
  readonly token?: string;
  readonly body?: string;
  readonly ifMatch?: string;
}

/** Status, headers and body ("" when there is none). */
export interface Response {
  readonly status: number;
  readonly headers: Readonly<Record<string, string>>;
  readonly body: string;
}

export function response(status: number, headers: Record<string, string> = {}, body = ""): Response {
  return { status, headers, body };
}
