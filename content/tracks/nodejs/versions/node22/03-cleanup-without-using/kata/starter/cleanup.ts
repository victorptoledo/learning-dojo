// Cleanup helpers for Node.js 22: no using, no DisposableStack, no RegExp.escape.
import type { FileHandle } from "node:fs/promises";

export type Cleanup = () => unknown;
export type Defer = (cleanup: Cleanup) => void;

export async function withResources<T>(fn: (defer: Defer) => Promise<T>): Promise<T> {
  throw new Error("todo: write withResources");
}

export async function tempDir(prefix: string, defer: Defer): Promise<string> {
  throw new Error("todo: write tempDir");
}

export async function openFile(path: string, flags: string, defer: Defer): Promise<FileHandle> {
  throw new Error("todo: write openFile");
}

export function escapeRegExp(text: string): string {
  throw new Error("todo: write escapeRegExp");
}
