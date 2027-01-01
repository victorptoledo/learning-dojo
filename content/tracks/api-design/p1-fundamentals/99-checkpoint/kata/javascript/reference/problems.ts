import { STATUS_CODES } from "node:http";
import { HttpError, type ApiRequest, type Reply } from "./http.ts";
import { InvalidParameter, InvalidRequest, OrderNotCancellable, OrderNotFound } from "./orders.ts";

/** The base of every problem type URI. */
export const TYPES = "https://api.dojo.example/problems/";

/** Turns anything a handler throws into an RFC 9457 problem detail. */
export function toProblem(error: unknown, request: ApiRequest): Reply {
  const problem = (status: number, type: string, title: string, detail: string, extensions = {}): Reply => ({
    status,
    headers: { "Content-Type": "application/problem+json" },
    body: { type, title, status, detail, instance: request.url.pathname, ...extensions },
  });
  if (error instanceof OrderNotFound) {
    return problem(404, `${TYPES}order-not-found`, "Order not found", error.message);
  }
  if (error instanceof OrderNotCancellable) {
    return problem(409, `${TYPES}order-not-cancellable`, "Order cannot be cancelled", error.message);
  }
  if (error instanceof InvalidParameter) {
    const { message, parameter } = error;
    return problem(400, `${TYPES}invalid-parameter`, "Invalid query parameter", message, { parameter });
  }
  if (error instanceof InvalidRequest) {
    const errors = error.errors.toSorted((a, b) => (a.pointer < b.pointer ? -1 : 1));
    const detail = `the request has ${errors.length} invalid field${errors.length === 1 ? "" : "s"}`;
    return problem(400, `${TYPES}validation-error`, "Invalid request", detail, { errors });
  }
  if (error instanceof HttpError) {
    return problem(error.status, "about:blank", STATUS_CODES[error.status] ?? "Error", error.message);
  }
  console.error(error);
  return problem(500, "about:blank", "Internal Server Error", "an unexpected error occurred");
}
