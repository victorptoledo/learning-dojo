import assert from "node:assert/strict";
import { test } from "node:test";
import { Isr, type Rendered } from "../site.ts";

/** A renderer the test drives: it records each call and answers what the test says, when it says. */
class Pages {
  calls: string[] = [];
  versions = new Map<string, number>();
  gone = new Set<string>();
  failing = false;
  private held: (() => void)[] = [];
  hold = false;

  render = async (path: string): Promise<Rendered | null> => {
    this.calls.push(path);
    if (this.hold) {
      await new Promise<void>((resolve) => this.held.push(resolve));
    }
    if (this.failing) {
      throw new Error("database down");
    }
    if (this.gone.has(path)) {
      return null;
    }
    const version = (this.versions.get(path) ?? 0) + 1;
    this.versions.set(path, version);
    return { html: `${path} v${version}`, tags: path.startsWith("/posts/") ? ["posts", path] : ["home"] };
  };

  release(): void {
    this.hold = false;
    for (const resolve of this.held.splice(0)) {
      resolve();
    }
  }
}

function clock() {
  const time = { now: 1_000_000 };
  return { time, now: () => time.now };
}

test("the first request renders, the next ones are hits until the page is stale", async () => {
  const pages = new Pages();
  const { time, now } = clock();
  const isr = new Isr(pages.render, now, 60);
  assert.deepEqual(await isr.get("/"), { status: 200, html: "/ v1", cache: "MISS" });
  time.now += 59_999;
  assert.deepEqual(await isr.get("/"), { status: 200, html: "/ v1", cache: "HIT" });
  assert.deepEqual(pages.calls, ["/"]);
  assert.equal(isr.revalidateSeconds, 60);
});

test("a stale page is served at once and regenerated once in the background", async () => {
  const pages = new Pages();
  const { time, now } = clock();
  const isr = new Isr(pages.render, now, 60);
  await isr.get("/");
  time.now += 60_000;
  pages.hold = true;
  assert.deepEqual(await isr.get("/"), { status: 200, html: "/ v1", cache: "STALE" });
  assert.deepEqual(await isr.get("/"), { status: 200, html: "/ v1", cache: "STALE" });
  assert.deepEqual(pages.calls, ["/", "/"], "a second regeneration was started");
  pages.release();
  await isr.settled();
  assert.deepEqual(await isr.get("/"), { status: 200, html: "/ v2", cache: "HIT" });
});

test("the regenerated page is fresh from when it was rendered", async () => {
  const pages = new Pages();
  const { time, now } = clock();
  const isr = new Isr(pages.render, now, 60);
  await isr.get("/");
  time.now += 90_000;
  await isr.get("/");
  await isr.settled();
  time.now += 59_000;
  assert.equal((await isr.get("/")).cache, "HIT");
});

test("concurrent first requests share one render", async () => {
  const pages = new Pages();
  const isr = new Isr(pages.render, clock().now, 60);
  pages.hold = true;
  const all = Promise.all([isr.get("/posts/a"), isr.get("/posts/a"), isr.get("/posts/a")]);
  await new Promise((resolve) => setImmediate(resolve));
  pages.release();
  const served = await all;
  assert.deepEqual(served.map((s) => s.html), ["/posts/a v1", "/posts/a v1", "/posts/a v1"]);
  assert.deepEqual(pages.calls, ["/posts/a"]);
});

test("an unknown page is a 404 that is not cached", async () => {
  const pages = new Pages();
  pages.gone.add("/nope");
  const isr = new Isr(pages.render, clock().now, 60);
  assert.deepEqual(await isr.get("/nope"), { status: 404, html: "", cache: "MISS" });
  assert.deepEqual(await isr.get("/nope"), { status: 404, html: "", cache: "MISS" });
  assert.deepEqual(pages.calls, ["/nope", "/nope"]);
});

test("a failed regeneration keeps serving the stale page and tries again", async () => {
  const pages = new Pages();
  const { time, now } = clock();
  const isr = new Isr(pages.render, now, 60);
  await isr.get("/");
  time.now += 61_000;
  pages.failing = true;
  assert.equal((await isr.get("/")).cache, "STALE");
  await isr.settled();
  pages.failing = false;
  assert.deepEqual(await isr.get("/"), { status: 200, html: "/ v1", cache: "STALE" });
  await isr.settled();
  assert.deepEqual(await isr.get("/"), { status: 200, html: "/ v2", cache: "HIT" });
  assert.deepEqual(pages.calls, ["/", "/", "/"]);
});

test("a page deleted at the source disappears after its regeneration", async () => {
  const pages = new Pages();
  const { time, now } = clock();
  const isr = new Isr(pages.render, now, 60);
  await isr.get("/posts/a");
  time.now += 61_000;
  pages.gone.add("/posts/a");
  assert.equal((await isr.get("/posts/a")).cache, "STALE");
  await isr.settled();
  assert.deepEqual(await isr.get("/posts/a"), { status: 404, html: "", cache: "MISS" });
});

test("revalidating a tag makes its pages stale at once, and only those", async () => {
  const pages = new Pages();
  const isr = new Isr(pages.render, clock().now, 3600);
  await isr.get("/");
  await isr.get("/posts/a");
  await isr.get("/posts/b");
  assert.equal(isr.revalidateTag("posts"), 2);
  assert.equal(isr.revalidateTag("/posts/b"), 1);
  assert.equal(isr.revalidateTag("unknown"), 0);
  assert.equal((await isr.get("/")).cache, "HIT");
  assert.equal((await isr.get("/posts/a")).cache, "STALE");
  await isr.settled();
  assert.deepEqual(await isr.get("/posts/a"), { status: 200, html: "/posts/a v2", cache: "HIT" });
});

test("the first render failing reaches the caller", async () => {
  const pages = new Pages();
  pages.failing = true;
  const isr = new Isr(pages.render, clock().now, 60);
  await assert.rejects(isr.get("/"), { message: "database down" });
  pages.failing = false;
  assert.equal((await isr.get("/")).cache, "MISS");
});
