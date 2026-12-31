import type { Server } from "node:http";
import type { Readable } from "node:stream";

export class BadLine extends Error {
  constructor(line: number, text: string) {
    super(`line ${line} is not a whole number: ${text}`);
    this.name = "BadLine";
  }
}

export interface Total {
  count: number;
  sum: number;
}

export async function sumLines(source: Readable): Promise<Total> {
  throw new Error("todo: write sumLines()");
}

export function createSumServer(): Server {
  throw new Error("todo: write createSumServer()");
}
