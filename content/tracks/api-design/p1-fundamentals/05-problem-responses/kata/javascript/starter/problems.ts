import type { ApiRequest, Reply } from "./http.ts";

/** The base of every problem type URI. */
export const TYPES = "https://api.dojo.example/problems/";

/** Turns anything a handler throws into an RFC 9457 problem detail. */
export function toProblem(error: unknown, request: ApiRequest): Reply {
  throw new Error("todo answer each kind of error with its problem; see the README");
}
