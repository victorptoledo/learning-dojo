import assert from "node:assert/strict";
import { mkdir, mkdtemp, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { before, test } from "node:test";
import { format, largest, main, USAGE } from "../big.ts";

let root = "";

before(async () => {
  root = await mkdtemp(path.join(tmpdir(), "big-"));
  await mkdir(path.join(root, "a", "deep"), { recursive: true });
  await mkdir(path.join(root, "empty"));
  await writeFile(path.join(root, "top.txt"), "x".repeat(10));
  await writeFile(path.join(root, "a", "same.txt"), "x".repeat(10));
  await writeFile(path.join(root, "a", "deep", "huge.bin"), "x".repeat(2048));
  await writeFile(path.join(root, "zero.txt"), "");
});

async function run(...argv: string[]) {
  const out: string[] = [];
  const err: string[] = [];
  const code = await main(argv, { stdout: (line) => out.push(line), stderr: (line) => err.push(line) });
  return { code, out, err };
}

test("finds files in every sub-folder, equal sizes by name", async () => {
  assert.deepEqual(await largest(root, 10), [
    { file: "a/deep/huge.bin", size: 2048 },
    { file: "a/same.txt", size: 10 },
    { file: "top.txt", size: 10 },
    { file: "zero.txt", size: 0 },
  ]);
});

test("returns at most count files", async () => {
  assert.equal((await largest(root, 2)).length, 2);
});

test("aligns the sizes", () => {
  assert.deepEqual(format([{ file: "a", size: 2048 }, { file: "b", size: 7 }]), ["  2048  a", "     7  b"]);
  assert.deepEqual(format([{ file: "a", size: 12345678 }, { file: "b", size: 7 }]), ["12345678  a", "       7  b"]);
  assert.deepEqual(format([]), []);
});

test("main prints the report", async () => {
  assert.deepEqual(await run(root, "2"), { code: 0, out: ["  2048  a/deep/huge.bin", "    10  a/same.txt"], err: [] });
  assert.equal((await run(root)).out.length, 4);
  assert.deepEqual(await run(path.join(root, "empty")), { code: 0, out: [], err: [] });
});

test("main explains wrong usage", async () => {
  for (const argv of [[], [root, "0"], [root, "1.5"], [root, "many"], [root, "1", "2"]]) {
    assert.deepEqual(await run(...argv), { code: 2, out: [], err: [USAGE] });
  }
});

test("main reports a missing folder", async () => {
  const missing = path.join(root, "nope");
  assert.deepEqual(await run(missing), { code: 2, out: [], err: [`error: no such folder: ${missing}`] });
});
