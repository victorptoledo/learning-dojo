/** Problem details (RFC 9457): precise for the client's mistakes, silent about our own. */
import { randomUUID } from "node:crypto";
import { STATUS_CODES } from "node:http";
import { Unauthorized } from "./authentication.ts";
import { GatewayUnavailable } from "./billing.ts";
import { HttpError, type ApiRequest, type Reply } from "./http.ts";

const TYPES = "https://api.dojo.example/problems/";

/** A mistake of the client, with everything its problem says. */
export class ClientMistake extends Error {
  readonly status: number;
  readonly kind: string;
  readonly title: string;

  constructor(status: number, kind: string, title: string, detail: string) {
    super(detail);
    this.status = status;
    this.kind = kind;
    this.title = title;
  }
}

function problem(status: number, kind: string, title: string, detail: string, headers = {}, more = {}): Reply {
  return {
    status,
    headers: { "Content-Type": "application/problem+json", ...headers },
    body: { type: TYPES + kind, title, status, detail, ...more },
  };
}

export function toProblem(error: unknown, _request: ApiRequest): Reply {
  if (error instanceof Unauthorized) {
    const detail = "a valid API key is required: Authorization: Bearer <key>";
    return problem(401, "unauthorized", "Unauthorized", detail, { "WWW-Authenticate": 'Bearer error="invalid_token"' });
  }
  if (error instanceof HttpError) {
    const title = STATUS_CODES[error.status] ?? "Error";
    return problem(error.status, "invalid-request", title, error.message, error.headers);
  }
  if (error instanceof ClientMistake) return problem(error.status, error.kind, error.title, error.message);
  if (error instanceof GatewayUnavailable) {
    const title = "Payment provider unavailable";
    const detail = "the provider is not answering; nothing was charged, retry later with the same key";
    return problem(503, "payment-provider-unavailable", title, detail, { "Retry-After": "30" });
  }
  // Our own bugs: log everything, tell the client nothing but an id to quote.
  const instance = `urn:uuid:${randomUUID()}`;
  console.error("unexpected error", instance, error);
  const detail = "something went wrong on our side; quote the instance if you contact support";
  return problem(500, "internal-error", "Internal Server Error", detail, {}, { instance });
}
