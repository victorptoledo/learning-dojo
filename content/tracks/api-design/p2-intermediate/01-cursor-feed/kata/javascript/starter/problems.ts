/** Problem details for the feed's errors. Written for you. */
import { STATUS_CODES } from "node:http";
import { InvalidCursor, InvalidParameter } from "./events.ts";
import { HttpError, type ApiRequest, type Reply } from "./http.ts";

const TYPES = "https://api.dojo.example/problems/";

export function toProblem(error: unknown, request: ApiRequest): Reply {
  const problem = (status: number, type: string, title: string, detail: string, extensions = {}): Reply => ({
    status,
    headers: { "Content-Type": "application/problem+json" },
    body: { type, title, status, detail, instance: request.url.pathname, ...extensions },
  });
  if (error instanceof InvalidCursor) {
    return problem(400, `${TYPES}invalid-cursor`, "Invalid cursor", error.message);
  }
  if (error instanceof InvalidParameter) {
    const { message, parameter } = error;
    return problem(400, `${TYPES}invalid-parameter`, "Invalid query parameter", message, { parameter });
  }
  if (error instanceof HttpError) {
    return problem(error.status, "about:blank", STATUS_CODES[error.status] ?? "Error", error.message);
  }
  console.error(error);
  return problem(500, "about:blank", "Internal Server Error", "an unexpected error occurred");
}
