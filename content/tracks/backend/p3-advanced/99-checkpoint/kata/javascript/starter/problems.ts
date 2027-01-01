/** The errors of the API and their problem details. Written for you. */
import { STATUS_CODES } from "node:http";
import { type ApiRequest, HttpError, type Reply } from "./http.ts";
import { UnknownCurrencyError } from "./rateProvider.ts";

/** The same answer whether the account does not exist or belongs to someone else. */
export function accountNotFound(): HttpError {
  return new HttpError(404, "account not found");
}

export function badRequest(message: string): HttpError {
  return new HttpError(400, message);
}

/** 503 with a Retry-After header in seconds. */
export function ratesUnavailable(retryAfterMs: number): HttpError {
  return new HttpError(503, "exchange rates are unavailable", { "Retry-After": `${Math.ceil(retryAfterMs / 1000)}` });
}

/** The user the gateway authenticated, or an `HttpError` 401. */
export function userOf(request: ApiRequest): string {
  const user = request.headers["x-user"];
  if (typeof user !== "string" || user === "") throw new HttpError(401, "no authenticated user");
  return user;
}

export function toProblem(error: unknown): Reply {
  const { status, message, headers } =
    error instanceof HttpError
      ? error
      : error instanceof UnknownCurrencyError
        ? badRequest(error.message)
        : new HttpError(500, "an unexpected error occurred");
  return {
    status,
    headers: { ...headers, "Content-Type": "application/problem+json" },
    body: { title: STATUS_CODES[status], status, detail: message },
  };
}
