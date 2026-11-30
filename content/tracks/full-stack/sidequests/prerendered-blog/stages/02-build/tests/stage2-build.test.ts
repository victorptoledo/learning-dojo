import assert from "node:assert/strict";
import { mkdtemp, readFile, readdir, rm, stat, utimes } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { MANIFEST, build, renderIndex, renderPost } from "../site.ts";
import { CACHING, HELLO, OLDER, post } from "./posts.ts";

async function folder(): Promise<string> {
  return mkdtemp(join(tmpdir(), "blog-"));
}

async function files(dir: string): Promise<string[]> {
  const entries = await readdir(dir, { recursive: true, withFileTypes: true });
  return entries
    .filter((entry) => entry.isFile())
    .map((entry) => join(entry.parentPath, entry.name).slice(dir.length + 1).replaceAll("\\", "/"))
    .sort();
}

test("a first build writes the index and one page per post, with a manifest", async () => {
  const out = await folder();
  const report = await build([HELLO, CACHING], out);
  assert.deepEqual(report, {
    written: ["index.html", "posts/caching-101.html", "posts/hello-world.html"],
    unchanged: [],
    removed: [],
  });
  assert.deepEqual(await files(out), [MANIFEST, "index.html", "posts/caching-101.html", "posts/hello-world.html"]);
  assert.equal(await readFile(join(out, "index.html"), "utf8"), renderIndex([HELLO, CACHING]));
  assert.equal(await readFile(join(out, "posts/hello-world.html"), "utf8"), renderPost(HELLO));
  const manifest = JSON.parse(await readFile(join(out, MANIFEST), "utf8"));
  assert.deepEqual(Object.keys(manifest).sort(), ["index.html", "posts/caching-101.html", "posts/hello-world.html"]);
  assert.match(manifest["index.html"], /^[0-9a-f]{64}$/);
});

test("a rebuild leaves unchanged pages alone, to the modification time", async () => {
  const out = await folder();
  await build([HELLO, CACHING], out);
  const old = new Date("2026-01-01T00:00:00Z");
  await utimes(join(out, "posts/hello-world.html"), old, old);

  const report = await build([HELLO, post({ ...CACHING, body: "Now with ETags." })], out);
  assert.deepEqual(report, {
    written: ["posts/caching-101.html"],
    unchanged: ["index.html", "posts/hello-world.html"],
    removed: [],
  });
  assert.equal((await stat(join(out, "posts/hello-world.html"))).mtime.getTime(), old.getTime());
});

test("a new post rewrites the index too", async () => {
  const out = await folder();
  await build([HELLO], out);
  const report = await build([HELLO, OLDER], out);
  assert.deepEqual(report.written, ["index.html", "posts/an-older-note.html"]);
  assert.deepEqual(report.unchanged, ["posts/hello-world.html"]);
});

test("a deleted post's page is removed", async () => {
  const out = await folder();
  await build([HELLO, CACHING], out);
  const report = await build([HELLO], out);
  assert.deepEqual(report, {
    written: ["index.html"],
    unchanged: ["posts/hello-world.html"],
    removed: ["posts/caching-101.html"],
  });
  assert.deepEqual(await files(out), [MANIFEST, "index.html", "posts/hello-world.html"]);
});

test("a page deleted by hand is written again", async () => {
  const out = await folder();
  await build([HELLO], out);
  await rm(join(out, "posts/hello-world.html"));
  assert.deepEqual((await build([HELLO], out)).written, ["posts/hello-world.html"]);
});

test("a broken or duplicated post fails the build before anything is written", async () => {
  const out = await folder();
  await assert.rejects(build([HELLO, post({ slug: "Bad Slug" })], out), { message: "bad slug: Bad Slug" });
  await assert.rejects(build([HELLO, CACHING, post({ title: "Again" })], out), { message: "duplicate slug: hello-world" });
  assert.deepEqual(await files(out), []);
});

test("a build into a folder that does not exist yet creates it", async () => {
  const out = join(await folder(), "deep", "site");
  await build([HELLO], out);
  assert.deepEqual(await files(out), [MANIFEST, "index.html", "posts/hello-world.html"]);
});
