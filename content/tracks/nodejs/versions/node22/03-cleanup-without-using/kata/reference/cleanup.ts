// Cleanup helpers for Node.js 22: no using, no DisposableStack, no RegExp.escape.
import { mkdtemp, open, rm } from "node:fs/promises";
import type { FileHandle } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";

export type Cleanup = () => unknown;
export type Defer = (cleanup: Cleanup) => void;

export async function withResources<T>(fn: (defer: Defer) => Promise<T>): Promise<T> {
  const cleanups: Cleanup[] = [];
  let failed = false;
  let failure: unknown;
  let result: T | undefined;
  try {
    result = await fn((cleanup) => {
      cleanups.push(cleanup);
    });
  } catch (error) {
    failed = true;
    failure = error;
  }
  const errors: unknown[] = [];
  for (const cleanup of cleanups.reverse()) {
    try {
      await cleanup();
    } catch (error) {
      errors.push(error);
    }
  }
  if (errors.length > 0) {
    throw new AggregateError(failed ? [failure, ...errors] : errors, "cleanup failed");
  }
  if (failed) {
    throw failure;
  }
  return result as T;
}

export async function tempDir(prefix: string, defer: Defer): Promise<string> {
  const path = await mkdtemp(join(tmpdir(), prefix));
  defer(() => rm(path, { recursive: true, force: true }));
  return path;
}

export async function openFile(path: string, flags: string, defer: Defer): Promise<FileHandle> {
  const handle = await open(path, flags);
  defer(() => handle.close());
  return handle;
}

export function escapeRegExp(text: string): string {
  return text.replace(/[\\^$.*+?()[\]{}|/]/g, "\\$&");
}
