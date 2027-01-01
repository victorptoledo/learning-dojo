/** Problem details (RFC 9457) for the errors of the billing API. */
import { STATUS_CODES } from "node:http";
import { Unauthorized } from "./authentication.ts";
import { HttpError, type ApiRequest, type Reply } from "./http.ts";

const TYPES = "https://api.dojo.example/problems/";

function problem(status: number, kind: string, title: string, detail: string, headers = {}, more = {}): Reply {
  return {
    status,
    headers: { "Content-Type": "application/problem+json", ...headers },
    body: { type: TYPES + kind, title, status, detail, ...more },
  };
}

export function toProblem(error: unknown, _request: ApiRequest): Reply {
  // Written for you, and correct: keep these two.
  if (error instanceof Unauthorized) {
    const detail = "a valid API key is required: Authorization: Bearer <key>";
    return problem(401, "unauthorized", "Unauthorized", detail, { "WWW-Authenticate": 'Bearer error="invalid_token"' });
  }
  if (error instanceof HttpError) {
    const title = STATUS_CODES[error.status] ?? "Error";
    return problem(error.status, "invalid-request", title, error.message, error.headers);
  }
  // So that support can debug from the screenshot (added during an incident).
  const trace = error instanceof Error ? error.stack : undefined;
  return problem(500, "internal-error", "Internal Server Error", String(error), {}, { trace });
}
