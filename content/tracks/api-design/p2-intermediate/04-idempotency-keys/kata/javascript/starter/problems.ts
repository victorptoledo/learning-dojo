/** Problem details for the errors. Written for you. */
import { STATUS_CODES } from "node:http";
import { HttpError, type ApiRequest, type Reply } from "./http.ts";
import { GatewayUnavailable, KeyMissing, KeyReused, RequestInProgress } from "./payments.ts";

const TYPES = "https://api.dojo.example/problems/";

export function problem(status: number, kind: string, title: string, detail: string, headers = {}): Reply {
  return {
    status,
    headers: { "Content-Type": "application/problem+json", ...headers },
    body: { type: TYPES + kind, title, status, detail },
  };
}

export function toProblem(error: unknown, _request: ApiRequest): Reply {
  if (error instanceof KeyMissing) {
    return problem(400, "idempotency-key-missing", "Idempotency key missing", error.message);
  }
  if (error instanceof KeyReused) {
    return problem(422, "idempotency-key-reused", "Idempotency key reused", error.message);
  }
  if (error instanceof RequestInProgress) {
    // The client should send the same request again a moment later.
    return problem(409, "request-in-progress", "Request in progress", error.message, { "Retry-After": "1" });
  }
  if (error instanceof GatewayUnavailable) {
    // Safe to retry with the same key.
    const title = "Payment gateway unavailable";
    return problem(503, "gateway-unavailable", title, error.message, { "Retry-After": "2" });
  }
  if (error instanceof HttpError) {
    return problem(error.status, "invalid-request", STATUS_CODES[error.status] ?? "Error", error.message);
  }
  console.error(error);
  return problem(500, "internal-error", "Internal Server Error", "an unexpected error occurred");
}
