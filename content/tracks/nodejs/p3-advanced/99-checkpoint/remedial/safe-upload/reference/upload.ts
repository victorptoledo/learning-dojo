import { open, rm } from "node:fs/promises";
import path from "node:path";
import type { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";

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
  const last = name.split(/[/\\]/).at(-1) ?? "";
  if (!/^[A-Za-z0-9][A-Za-z0-9 ._-]{0,99}$/.test(last)) throw new UploadError("bad-name");
  return last;
}

export async function saveUpload(
  folder: string,
  name: string,
  source: Readable,
  maxBytes: number,
): Promise<{ file: string; bytes: number }> {
  const file = path.join(folder, safeName(name));
  const handle = await open(file, "wx").catch((error: NodeJS.ErrnoException) => {
    throw error.code === "EEXIST" ? new UploadError("exists") : error;
  });
  let bytes = 0;
  try {
    await pipeline(
      source,
      async function* (chunks: AsyncIterable<Buffer | string>) {
        for await (const chunk of chunks) {
          bytes += Buffer.byteLength(chunk);
          if (bytes > maxBytes) throw new UploadError("too-large");
          yield chunk;
        }
      },
      handle.createWriteStream(),
    );
  } catch (error) {
    await rm(file, { force: true });
    throw error;
  }
  return { file, bytes };
}
