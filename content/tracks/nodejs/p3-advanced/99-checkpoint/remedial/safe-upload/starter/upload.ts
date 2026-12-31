import type { Readable } from "node:stream";

export type UploadProblem = "bad-name" | "exists" | "too-large";

export class UploadError extends Error {
  readonly code: UploadProblem;

  constructor(code: UploadProblem) {
    super(code);
    this.name = "UploadError";
    this.code = code;
  }
}

export function safeName(name: string): string {
  throw new Error("todo: write safeName()");
}

export async function saveUpload(
  folder: string,
  name: string,
  source: Readable,
  maxBytes: number,
): Promise<{ file: string; bytes: number }> {
  throw new Error("todo: write saveUpload()");
}
