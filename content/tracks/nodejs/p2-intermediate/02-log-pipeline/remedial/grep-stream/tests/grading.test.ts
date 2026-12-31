import assert from "node:assert/strict";
import { Readable, Writable } from "node:stream";
import { test } from "node:test";
import { grep, lines, matching, numbered } from "../grep.ts";

async function all<T>(source: AsyncIterable<T>): Promise<T[]> {
  const found: T[] = [];
  for await (const item of source) found.push(item);
  return found;
}

const from = <T>(...items: T[]) => Readable.from(items) as AsyncIterable<T>;

test("lines joins what the chunks split", async () => {
  assert.deepEqual(await all(lines(from("on", "e\r", "\ntwo\n\nfo", "ur"))), ["one", "two", "", "four"]);
});

test("lines ends with or without a last newline", async () => {
  assert.deepEqual(await all(lines(from("a\n"))), ["a"]);
  assert.deepEqual(await all(lines(from<string>())), []);
});

test("a character split over two chunks stays whole", async () => {
  const bytes = Buffer.from("café\nnaïve\n");
  const chunks = Array.from(bytes, (byte) => Buffer.from([byte]));
  assert.deepEqual(await all(lines(from(...chunks))), ["café", "naïve"]);
});

test("matching counts every line of the input", async () => {
  assert.deepEqual(await all(matching("a")(from("b", "a", "", "cab"))), [
    { line: "a", number: 2 },
    { line: "cab", number: 4 },
  ]);
});

test("numbered writes one line per match", async () => {
  assert.deepEqual(await all(numbered(from({ line: "x", number: 7 }))), ["7: x\n"]);
});

test("grep does not read far ahead of a slow writer", async () => {
  let read = 0;
  const input = Readable.from(
    (function* () {
      for (; read < 20_000; read += 1) yield Buffer.from(`hit ${"x".repeat(200)}\n`);
    })(),
  );
  let writes = 0;
  let readAtTen = 0;
  const output = new Writable({
    highWaterMark: 1,
    write(_chunk, _encoding, done) {
      writes += 1;
      if (writes === 10) readAtTen = read;
      if (writes <= 10) setTimeout(done, 1);
      else done();
    },
  });
  assert.equal(await grep(input, output, "hit"), 20_000);
  assert.ok(readAtTen < 2_000, `read ${readAtTen} lines while only 10 were written`);
});

test("grep rejects when the input fails", async () => {
  const input = new Readable({
    read() {
      this.destroy(new Error("disk on fire"));
    },
  });
  await assert.rejects(grep(input, new Writable({ write: (_c, _e, done) => done() }), "x"), /disk on fire/);
});
