import { STATUS_CODES } from "node:http";
import { AccountFrozen, AccountNotFound, InsufficientFunds, InvalidRequest } from "./bank.ts";
import { HttpError, type ApiRequest, type Reply } from "./http.ts";

/** The base of every problem type URI. */
export const TYPES = "https://api.dojo.example/problems/";

/** Turns anything a handler throws into an RFC 9457 problem detail. */
export function toProblem(error: unknown, request: ApiRequest): Reply {
  if (error instanceof AccountNotFound) {
    return problem(request, 404, "Account not found", error.message, "account-not-found");
  }
  if (error instanceof AccountFrozen) {
    return problem(request, 409, "Account frozen", error.message, "account-frozen");
  }
  if (error instanceof InsufficientFunds) {
    return problem(request, 422, "Insufficient funds", error.message, "insufficient-funds", {
      balance: error.balanceCents,
      requested: error.requestedCents,
    });
  }
  if (error instanceof InvalidRequest) {
    const errors = error.errors.toSorted((a, b) => (a.pointer < b.pointer ? -1 : 1));
    const detail = `the request has ${errors.length} invalid field${errors.length === 1 ? "" : "s"}`;
    return problem(request, 400, "Invalid request", detail, "validation-error", { errors });
  }
  if (error instanceof HttpError) {
    // The router's own errors, such as an unknown path.
    const reply = problem(request, error.status, STATUS_CODES[error.status] ?? "Error", error.message);
    return { ...reply, headers: { ...error.headers, ...reply.headers } };
  }
  // Anything else is our bug: log it, and tell the client nothing about our internals.
  console.error(`unexpected error on ${request.url.pathname}`, error);
  return problem(request, 500, "Internal Server Error", "an unexpected error occurred");
}

function problem(
  request: ApiRequest,
  status: number,
  title: string,
  detail: string,
  kind?: string,
  extensions: Record<string, unknown> = {},
): Reply {
  const type = kind ? TYPES + kind : "about:blank";
  return {
    status,
    headers: { "Content-Type": "application/problem+json" },
    body: { type, title, status, detail, instance: request.url.pathname, ...extensions },
  };
}
