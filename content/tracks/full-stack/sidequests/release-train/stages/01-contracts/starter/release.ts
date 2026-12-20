// A release train: contracts, affected-only builds, infrastructure plans, feature flags and canaries.
// The README of each stage lists the rules.

export interface Request {
  method: string;
  path: string;
  body?: unknown;
}

export interface Response {
  status: number;
  body?: unknown;
}

export interface Interaction {
  description: string;
  request: Request;
  response: { status: number; body?: unknown };
}

export interface Verification {
  description: string;
  ok: boolean;
  problems: string[];
}

export function like(example: unknown): { $like: unknown } {
  return { $like: example };
}

export function eachLike(example: unknown, min = 1): { $eachLike: unknown; min: number } {
  return { $eachLike: example, min };
}

export function regex(pattern: string, example: string): { $regex: string; example: string } {
  return { $regex: pattern, example };
}

export function exampleOf(expected: unknown): unknown {
  throw new Error(`todo: build the example of ${typeof expected}`);
}

export function matchBody(expected: unknown, actual: unknown, path = "$"): string[] {
  throw new Error(`todo: match ${typeof expected} against ${typeof actual} at ${path}`);
}

export async function verifyContract(interactions: Interaction[], handler: (request: Request) => Promise<Response>): Promise<Verification[]> {
  throw new Error(`todo: verify ${interactions.length} interactions with ${handler.name}`);
}
