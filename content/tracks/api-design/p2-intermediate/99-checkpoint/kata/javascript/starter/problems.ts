/** Problem details. Written for you. */
import { STATUS_CODES } from "node:http";
import { CustomerNotFound, InvalidRequest } from "./customers.ts";
import { HttpError, type ApiRequest, type Reply } from "./http.ts";

const TYPES = "https://api.dojo.example/problems/";

export function toProblem(error: unknown, request: ApiRequest): Reply {
  const problem = (status: number, type: string, title: string, detail: string): Reply => ({
    status,
    headers: { "Content-Type": "application/problem+json" },
    body: { type, title, status, detail, instance: request.url.pathname },
  });
  if (error instanceof CustomerNotFound) {
    return problem(404, `${TYPES}customer-not-found`, "Customer not found", error.message);
  }
  if (error instanceof InvalidRequest) {
    return problem(400, `${TYPES}validation-error`, "Invalid request", error.message);
  }
  if (error instanceof HttpError) {
    return problem(error.status, "about:blank", STATUS_CODES[error.status] ?? "Error", error.message);
  }
  console.error(error);
  return problem(500, "about:blank", "Internal Server Error", "an unexpected error occurred");
}
