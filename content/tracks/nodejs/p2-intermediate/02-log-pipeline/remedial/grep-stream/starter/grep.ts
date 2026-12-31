import type { Readable, Writable } from "node:stream";

export interface Match {
  line: string;
  number: number;
}

type Chunks = AsyncIterable<Buffer | string>;

export async function* lines(source: Chunks): AsyncGenerator<string> {
  throw new Error("todo: write lines()");
}

export function matching(word: string): (source: AsyncIterable<string>) => AsyncGenerator<Match> {
  throw new Error("todo: write matching()");
}

export async function* numbered(source: AsyncIterable<Match>): AsyncGenerator<string> {
  throw new Error("todo: write numbered()");
}

export async function grep(input: Readable, output: Writable, word: string): Promise<number> {
  throw new Error("todo: write grep()");
}
