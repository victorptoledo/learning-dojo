import { createServer, type IncomingMessage, type Server, type ServerResponse } from "node:http";
import { createInterface } from "node:readline";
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
  const total: Total = { count: 0, sum: 0 };
  let number = 0;
  for await (const line of createInterface({ input: source, crlfDelay: Infinity })) {
    number += 1;
    const text = line.trim();
    if (text === "") continue;
    if (!/^-?\d+$/.test(text)) throw new BadLine(number, text);
    total.count += 1;
    total.sum += Number(text);
  }
  return total;
}

function sendJson(res: ServerResponse, status: number, body: unknown): void {
  res.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify(body));
}

async function handle(req: IncomingMessage, res: ServerResponse): Promise<void> {
  if (req.method !== "POST" || req.url !== "/sum") {
    req.resume();
    return sendJson(res, 404, { error: "not found" });
  }
  sendJson(res, 200, await sumLines(req));
}

export function createSumServer(): Server {
  return createServer((req, res) => {
    handle(req, res).catch((error: unknown) => {
      req.resume();
      if (error instanceof BadLine) return sendJson(res, 400, { error: error.message });
      console.error(error);
      sendJson(res, 500, { error: "internal error" });
    });
  });
}
