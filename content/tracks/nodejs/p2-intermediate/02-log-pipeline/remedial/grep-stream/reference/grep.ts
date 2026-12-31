import type { Readable, Writable } from "node:stream";
import { pipeline } from "node:stream/promises";
import { StringDecoder } from "node:string_decoder";

export interface Match {
  line: string;
  number: number;
}

type Chunks = AsyncIterable<Buffer | string>;

export async function* lines(source: Chunks): AsyncGenerator<string> {
  const decoder = new StringDecoder("utf8");
  let rest = "";
  for await (const chunk of source) {
    rest += typeof chunk === "string" ? chunk : decoder.write(chunk);
    const parts = rest.split("\n");
    rest = parts.pop() ?? "";
    for (const part of parts) yield part.replace(/\r$/, "");
  }
  rest += decoder.end();
  if (rest !== "") yield rest;
}

export function matching(word: string): (source: AsyncIterable<string>) => AsyncGenerator<Match> {
  return async function* (source) {
    let number = 0;
    for await (const line of source) {
      number += 1;
      if (line.includes(word)) yield { line, number };
    }
  };
}

export async function* numbered(source: AsyncIterable<Match>): AsyncGenerator<string> {
  for await (const { line, number } of source) yield `${number}: ${line}\n`;
}

export async function grep(input: Readable, output: Writable, word: string): Promise<number> {
  let count = 0;
  await pipeline(
    input,
    lines,
    matching(word),
    async function* (source: AsyncIterable<Match>) {
      for await (const match of source) {
        count += 1;
        yield match;
      }
    },
    numbered,
    output,
  );
  return count;
}
