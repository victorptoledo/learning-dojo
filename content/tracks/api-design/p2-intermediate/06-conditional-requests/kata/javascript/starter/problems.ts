/** Problem details for the documents API. Written for you. */
import { STATUS_CODES } from "node:http";
import { DocumentNotFound, PreconditionFailed, PreconditionRequired } from "./documents.ts";
import { HttpError, type ApiRequest, type Reply } from "./http.ts";

const TYPES = "https://api.dojo.example/problems/";

export function toProblem(error: unknown, request: ApiRequest): Reply {
  const problem = (status: number, type: string, title: string, detail: string): Reply => ({
    status,
    headers: { "Content-Type": "application/problem+json" },
    body: { type, title, status, detail, instance: request.url.pathname },
  });
  if (error instanceof DocumentNotFound) {
    return problem(404, `${TYPES}document-not-found`, "Document not found", error.message);
  }
  if (error instanceof PreconditionRequired) {
    return problem(428, `${TYPES}precondition-required`, "Precondition required", error.message);
  }
  if (error instanceof PreconditionFailed) {
    return problem(412, `${TYPES}precondition-failed`, "Precondition failed", error.message);
  }
  if (error instanceof HttpError) {
    return problem(error.status, "about:blank", STATUS_CODES[error.status] ?? "Error", error.message);
  }
  console.error(error);
  return problem(500, "about:blank", "Internal Server Error", "an unexpected error occurred");
}
