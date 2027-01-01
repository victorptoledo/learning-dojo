import { type ApiRequest, HttpError, type Reply } from "./http.ts";

/** Problem details (RFC 9457). The router's errors already get theirs; add what the rules need. */
import { STATUS_CODES } from "node:http";

export const TYPES = "https://api.dojo.example/problems/";

export function problem(status: number, kind: string, title: string, detail: string, headers = {}): Reply {
  return {
    status,
    headers: { "Content-Type": "application/problem+json", ...headers },
    body: { type: TYPES + kind, title, status, detail },
  };
}

export function toProblem(error: unknown, _request: ApiRequest): Reply {
  if (error instanceof HttpError) {
    const title = STATUS_CODES[error.status] ?? "Error";
    return problem(error.status, "invalid-request", title, error.message, error.headers);
  }
  console.error(error);
  return problem(500, "internal-error", "Internal Server Error", "an unexpected error occurred");
}
