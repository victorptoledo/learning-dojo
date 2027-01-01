/** Problem details for every error. Written for you. */
import { STATUS_CODES } from "node:http";
import { HttpError, type Reply } from "./http.ts";

export function toProblem(error: unknown): Reply {
  if (!(error instanceof HttpError)) console.error(error);
  const { status, message, headers } =
    error instanceof HttpError ? error : new HttpError(500, "an unexpected error occurred");
  return {
    status,
    headers: { ...headers, "Content-Type": "application/problem+json" },
    body: { title: STATUS_CODES[status], status, detail: message },
  };
}
