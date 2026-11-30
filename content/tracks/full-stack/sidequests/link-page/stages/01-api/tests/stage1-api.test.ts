import assert from "node:assert/strict";
import type { AddressInfo } from "node:net";
import { after, describe, test } from "node:test";
import { createApp } from "../links.ts";

const servers: { close(): void; closeAllConnections(): void }[] = [];
after(() => {
  for (const server of servers) {
    server.closeAllConnections();
    server.close();
  }
});

interface Reply {
  status: number;
  type: string;
  body: any;
}

async function start() {
  const server = createApp();
  servers.push(server);
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  return async (method: string, path: string, json?: unknown, raw?: string): Promise<Reply> => {
    const init: RequestInit = { method };
    if (json !== undefined || raw !== undefined) {
      init.body = raw ?? JSON.stringify(json);
      init.headers = { "content-type": "application/json" };
    }
    const response = await fetch(base + path, init);
    const text = await response.text();
    return { status: response.status, type: response.headers.get("content-type") ?? "", body: text ? JSON.parse(text) : undefined };
  };
}

const LINKS = {
  title: " Ada's links ",
  links: [
    { title: "Blog ", url: "https://ada.example/blog" },
    { title: "Talks", url: "http://ada.example/talks" },
  ],
};

describe("GET /api/page", () => {
  test("a new page is titled My links and has no links", async () => {
    const call = await start();
    const reply = await call("GET", "/api/page");
    assert.equal(reply.status, 200);
    assert.match(reply.type, /^application\/json/);
    assert.deepEqual(reply.body, { title: "My links", links: [] });
  });
});

describe("PUT /api/page", () => {
  test("replaces the page, trims texts and gives new links ids and zero clicks", async () => {
    const call = await start();
    const reply = await call("PUT", "/api/page", LINKS);
    assert.equal(reply.status, 200, JSON.stringify(reply.body));
    const [blog, talks] = reply.body.links;
    assert.equal(reply.body.title, "Ada's links");
    assert.deepEqual({ ...blog, id: undefined }, { id: undefined, title: "Blog", url: "https://ada.example/blog", clicks: 0 });
    assert.equal(typeof blog.id, "string");
    assert.notEqual(blog.id, talks.id);
    assert.deepEqual((await call("GET", "/api/page")).body, reply.body);
  });

  test("links that keep their id keep their clicks, in the new order", async () => {
    const call = await start();
    const first = (await call("PUT", "/api/page", LINKS)).body;
    const [blog, talks] = first.links;
    await call("POST", "/api/clicks", { id: talks.id });
    await call("POST", "/api/clicks", { id: talks.id });
    const reply = await call("PUT", "/api/page", {
      title: "Ada",
      links: [{ id: talks.id, title: "Talks", url: talks.url }, { title: "New", url: "https://ada.example/new" }],
    });
    assert.equal(reply.status, 200);
    assert.deepEqual(reply.body.links.map((l: any) => [l.title, l.clicks]), [["Talks", 2], ["New", 0]]);
    assert.ok(!reply.body.links.some((l: any) => l.id === blog.id), "a link left out is removed");
    assert.ok(reply.body.links[1].id !== blog.id, "a removed id is not reused");
  });

  test("every problem at once, as problem details with JSON pointers", async () => {
    const call = await start();
    const reply = await call("PUT", "/api/page", {
      title: "   ",
      links: [
        { title: "ok", url: "https://ok.example" },
        { title: "", url: "javascript:alert(1)" },
        { id: "nope", title: "x".repeat(81), url: "ftp://files.example" },
      ],
    });
    assert.equal(reply.status, 400);
    assert.match(reply.type, /^application\/problem\+json/);
    assert.equal(reply.body.status, 400);
    assert.equal(typeof reply.body.title, "string");
    assert.deepEqual(reply.body.errors.map((e: any) => e.pointer), [
      "/title",
      "/links/1/title",
      "/links/1/url",
      "/links/2/id",
      "/links/2/title",
      "/links/2/url",
    ]);
    assert.ok(reply.body.errors.every((e: any) => typeof e.detail === "string" && e.detail.length > 0));
    assert.deepEqual((await call("GET", "/api/page")).body, { title: "My links", links: [] }, "nothing was saved");
  });

  test("limits: a 60-character title and 20 links", async () => {
    const call = await start();
    const many = Array.from({ length: 21 }, (_, i) => ({ title: `L${i}`, url: `https://x.example/${i}` }));
    assert.equal((await call("PUT", "/api/page", { title: "t".repeat(60), links: many.slice(0, 20) })).status, 200);
    const reply = await call("PUT", "/api/page", { title: "t".repeat(61), links: many });
    assert.deepEqual(reply.body.errors.map((e: any) => e.pointer), ["/title", "/links"]);
  });

  test("the same id twice is a problem", async () => {
    const call = await start();
    const [blog] = (await call("PUT", "/api/page", LINKS)).body.links;
    const reply = await call("PUT", "/api/page", { title: "t", links: [blog, blog] });
    assert.equal(reply.status, 400);
    assert.deepEqual(reply.body.errors.map((e: any) => e.pointer), ["/links/1/id"]);
  });

  test("a body that is not JSON, or not an object, is a 400 problem", async () => {
    const call = await start();
    for (const raw of ["{nope", "[1, 2]", "null"]) {
      const reply = await call("PUT", "/api/page", undefined, raw);
      assert.equal(reply.status, 400, raw);
      assert.match(reply.type, /^application\/problem\+json/);
    }
  });
});

describe("POST /api/clicks", () => {
  test("counts a click with 204 and no body", async () => {
    const call = await start();
    const [blog] = (await call("PUT", "/api/page", LINKS)).body.links;
    const reply = await call("POST", "/api/clicks", { id: blog.id });
    assert.equal(reply.status, 204);
    assert.equal(reply.body, undefined);
    assert.equal((await call("GET", "/api/page")).body.links[0].clicks, 1);
  });

  test("an unknown link is a 404 problem", async () => {
    const call = await start();
    const reply = await call("POST", "/api/clicks", { id: "ghost" });
    assert.equal(reply.status, 404);
    assert.match(reply.type, /^application\/problem\+json/);
  });
});

describe("everything else", () => {
  test("wrong methods are 405 problems and unknown paths 404 problems", async () => {
    const call = await start();
    for (const [method, path] of [["DELETE", "/api/page"], ["GET", "/api/clicks"]] as const) {
      const reply = await call(method, path);
      assert.equal(reply.status, 405, `${method} ${path}`);
      assert.match(reply.type, /^application\/problem\+json/);
    }
    assert.equal((await call("GET", "/api/nothing")).status, 404);
  });

  test("each server keeps its own page", async () => {
    const one = await start();
    const two = await start();
    await one("PUT", "/api/page", LINKS);
    assert.deepEqual((await two("GET", "/api/page")).body.links, []);
  });
});
