import assert from "node:assert/strict";
import { mkdtemp, readdir, readFile, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { Readable } from "node:stream";
import { beforeEach, test } from "node:test";
import { safeName, saveUpload, UploadError, type UploadProblem } from "../upload.ts";

let folder = "";

beforeEach(async () => {
  folder = await mkdtemp(path.join(tmpdir(), "upload-"));
});

const problem = (code: UploadProblem) => (error: unknown) => error instanceof UploadError && error.code === code;

test("safeName refuses dangerous names", () => {
  for (const name of ["", "..", ".bashrc", "a/..", "a/", "a\0.txt", "-rf", "x".repeat(101), "a\nb", "ä.txt"]) {
    assert.throws(() => safeName(name), problem("bad-name"), JSON.stringify(name));
  }
  assert.equal(safeName("x".repeat(100)).length, 100);
  assert.equal(safeName("../../etc/passwd"), "passwd");
});

test("writes the file inside the folder", async () => {
  const saved = await saveUpload(folder, "../../notes.txt", Readable.from([Buffer.from("hé"), Buffer.from("llo")]), 100);
  assert.deepEqual(saved, { file: path.join(folder, "notes.txt"), bytes: 6 });
  assert.equal(await readFile(saved.file, "utf8"), "héllo");
});

test("never replaces a file, and does not delete it either", async () => {
  await writeFile(path.join(folder, "a.txt"), "mine");
  await assert.rejects(saveUpload(folder, "a.txt", Readable.from(["theirs"]), 100), problem("exists"));
  assert.equal(await readFile(path.join(folder, "a.txt"), "utf8"), "mine");
});

test("accepts exactly the limit and refuses one byte more", async () => {
  assert.equal((await saveUpload(folder, "a.txt", Readable.from([Buffer.alloc(10)]), 10)).bytes, 10);
  await assert.rejects(saveUpload(folder, "b.txt", Readable.from([Buffer.alloc(10), Buffer.alloc(1)]), 10), problem("too-large"));
  assert.deepEqual(await readdir(folder), ["a.txt"], "a refused upload leaves nothing behind");
});

test("stops reading an endless upload", async () => {
  let chunks = 0;
  const source = Readable.from(
    (function* () {
      for (; chunks < 100_000; chunks += 1) yield Buffer.alloc(1000);
    })(),
  );
  await assert.rejects(saveUpload(folder, "a.bin", source, 5000), problem("too-large"));
  assert.ok(chunks < 1000, `read ${chunks} chunks`);
});

test("a broken connection leaves nothing behind", async () => {
  const source = Readable.from(
    (function* () {
      yield Buffer.from("half");
      throw new Error("connection lost");
    })(),
  );
  await assert.rejects(saveUpload(folder, "a.txt", source, 100), /connection lost/);
  assert.deepEqual(await readdir(folder), []);
});

test("other errors stay as they are", async () => {
  await assert.rejects(saveUpload(path.join(folder, "nope"), "a.txt", Readable.from(["x"]), 100), { code: "ENOENT" });
});
