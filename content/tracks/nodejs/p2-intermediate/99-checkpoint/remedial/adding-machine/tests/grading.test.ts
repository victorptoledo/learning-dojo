import assert from "node:assert/strict";
import type { Server } from "node:http";
import type { AddressInfo } from "node:net";
import { Readable } from "node:stream";
import { after, before, describe, test } from "node:test";
import { BadLine, createSumServer, sumLines } from "../sum.ts";

describe("sumLines", () => {
  test("joins split lines, skips empty ones and accepts a negative number", async () => {
    assert.deepEqual(await sumLines(Readable.from(["1", "0\r\n\r", "\n -4 \n", "5"])), { count: 3, sum: 11 });
    assert.deepEqual(await sumLines(Readable.from([""])), { count: 0, sum: 0 });
  });

  test("reports the line that is not a number", async () => {
    for (const [text, message] of [
      ["1\n\nten\n", "line 3 is not a whole number: ten"],
      ["1.5\n", "line 1 is not a whole number: 1.5"],
    ] as const) {
      await assert.rejects(sumLines(Readable.from([text])), (error: unknown) => {
        assert.ok(error instanceof BadLine);
        assert.equal(error.message, message);
        return true;
      });
    }
  });

  test("stops reading at a bad line", async () => {
    let read = 0;
    const source = Readable.from(
      (function* () {
        yield "oops\n";
        for (; read < 50_000; read += 1) yield "1\n";
      })(),
    );
    await assert.rejects(sumLines(source), BadLine);
    assert.ok(read < 25_000, `read ${read} more lines`);
  });
});

describe("the server", () => {
  let server: Server;
  let base = "";

  before(async () => {
    server = createSumServer();
    await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });

  after(() => {
    server?.closeAllConnections();
    server?.close();
  });

  const post = async (path: string, body: string) => {
    const response = await fetch(`${base}${path}`, { method: "POST", body });
    assert.match(response.headers.get("content-type") ?? "", /^application\/json/);
    return { status: response.status, body: await response.json() };
  };

  test("adds up a long body", async () => {
    assert.deepEqual(await post("/sum", "2\n".repeat(100_000)), { status: 200, body: { count: 100_000, sum: 200_000 } });
  });

  test("answers 400 for a bad line, also in a long body, and goes on", async () => {
    assert.deepEqual(await post("/sum", `1\nten\n${"3\n".repeat(200_000)}`), {
      status: 400,
      body: { error: "line 2 is not a whole number: ten" },
    });
    assert.equal((await post("/sum", "1\n")).status, 200);
  });

  test("answers 404 elsewhere", async () => {
    assert.deepEqual(await post("/total", "1\n"), { status: 404, body: { error: "not found" } });
    assert.equal((await fetch(`${base}/sum`)).status, 404);
  });
});
