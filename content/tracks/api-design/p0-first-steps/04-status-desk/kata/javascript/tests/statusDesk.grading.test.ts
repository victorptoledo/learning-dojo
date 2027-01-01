import assert from "node:assert/strict";
import { test } from "node:test";
import { response, type Method, type Request, type Response } from "../messages.ts";
import { ArticlesApi } from "../articlesApi.ts";
import { isIdempotent, isSafe, mayRetry } from "../methods.ts";

const COLLECTION_ALLOW = "GET, HEAD, POST, OPTIONS";
const ITEM_ALLOW = "GET, HEAD, PUT, PATCH, DELETE, OPTIONS";
const METHODS: Method[] = ["GET", "HEAD", "OPTIONS", "POST", "PUT", "PATCH", "DELETE"];

function seeded(): ArticlesApi {
  const api = new ArticlesApi();
  api.seed(1, "Status codes");
  api.seed(2, "Idempotency");
  return api;
}

function read(api: ArticlesApi, path: string): Response {
  return api.handle({ method: "GET", path, token: "reader" });
}

function write(api: ArticlesApi, method: Method, path: string, body?: string, ifMatch?: string): Response {
  const request: Request = { method, path, token: "writer", ...(body !== undefined && { body }) };
  return api.handle(ifMatch === undefined ? request : { ...request, ifMatch });
}

test("safe and idempotent methods", () => {
  assert.deepEqual(METHODS.filter(isSafe), ["GET", "HEAD", "OPTIONS"]);
  assert.deepEqual(METHODS.filter(isIdempotent), ["GET", "HEAD", "OPTIONS", "PUT", "DELETE"]);
});

test("retries need idempotency or a key", () => {
  assert.equal(mayRetry("PUT", false), true);
  assert.equal(mayRetry("DELETE", false), true);
  assert.equal(mayRetry("POST", false), false);
  assert.equal(mayRetry("POST", true), true);
  assert.equal(mayRetry("PATCH", false), false);
});

test("unknown paths are 404 before anything else", () => {
  for (const path of ["/books", "/articles/", "/articles/abc", "/articles/0", "/articles/1/comments"]) {
    assert.deepEqual(seeded().handle({ method: "GET", path }), response(404), path);
  }
});

test("missing or unknown tokens are 401 with a challenge", () => {
  const challenge = response(401, { "WWW-Authenticate": "Bearer" });
  assert.deepEqual(seeded().handle({ method: "GET", path: "/articles/1" }), challenge);
  assert.deepEqual(seeded().handle({ method: "DELETE", path: "/articles", token: "admin" }), challenge);
});

test("lists ids in order, and HEAD has no body", () => {
  const api = seeded();
  api.seed(10, "Caching");
  assert.deepEqual(read(api, "/articles"), response(200, {}, "1,2,10"));
  assert.deepEqual(api.handle({ method: "HEAD", path: "/articles", token: "reader" }), response(200));
});

test("an item has an ETag, and HEAD has no body", () => {
  assert.deepEqual(read(seeded(), "/articles/2"), response(200, { ETag: '"v1"' }, "Idempotency"));
  const head = seeded().handle({ method: "HEAD", path: "/articles/2", token: "reader" });
  assert.deepEqual(head, response(200, { ETag: '"v1"' }));
});

test("a missing item is 404", () => {
  assert.deepEqual(read(seeded(), "/articles/7"), response(404));
  assert.deepEqual(write(seeded(), "PATCH", "/articles/7", "x"), response(404));
});

test("OPTIONS lists the methods", () => {
  const options = (path: string) => seeded().handle({ method: "OPTIONS", path, token: "reader" });
  assert.deepEqual(options("/articles"), response(204, { Allow: COLLECTION_ALLOW }));
  assert.deepEqual(options("/articles/9"), response(204, { Allow: ITEM_ALLOW }));
});

test("a method the resource does not support is 405 with Allow", () => {
  assert.deepEqual(write(seeded(), "DELETE", "/articles"), response(405, { Allow: COLLECTION_ALLOW }));
  const post = seeded().handle({ method: "POST", path: "/articles/1", token: "reader" });
  assert.deepEqual(post, response(405, { Allow: ITEM_ALLOW }));
});

test("readers may not write", () => {
  const asReader = (method: Method, path: string) => seeded().handle({ method, path, token: "reader", body: "New" });
  assert.deepEqual(asReader("POST", "/articles"), response(403));
  assert.deepEqual(asReader("DELETE", "/articles/1"), response(403));
  assert.deepEqual(asReader("DELETE", "/articles/99"), response(403));
});

test("POST creates with a Location", () => {
  const api = seeded();
  assert.deepEqual(
    write(api, "POST", "/articles", "  Pagination "),
    response(201, { Location: "/articles/3", ETag: '"v1"' }, "Pagination"),
  );
  assert.equal(read(api, "/articles/3").body, "Pagination");
});

test("POST is not idempotent", () => {
  const api = seeded();
  write(api, "POST", "/articles", "Pagination");
  assert.equal(write(api, "POST", "/articles", "PAGINATION").status, 409);
  assert.equal(read(api, "/articles").body, "1,2,3");
});

test("invalid titles are 422 and create nothing", () => {
  const api = seeded();
  for (const title of [undefined, "", "   ", "x".repeat(81)]) {
    assert.deepEqual(write(api, "POST", "/articles", title), response(422));
  }
  assert.equal(write(api, "POST", "/articles", "x".repeat(80)).status, 201);
  assert.equal(read(api, "/articles").body, "1,2,3");
});

test("PUT replaces and bumps the version", () => {
  const api = seeded();
  const replaced = response(200, { ETag: '"v2"' }, "Status codes, revised");
  assert.deepEqual(write(api, "PUT", "/articles/1", "Status codes, revised"), replaced);
  assert.deepEqual(read(api, "/articles/1"), replaced);
});

test("PUT on a missing item creates it", () => {
  const api = seeded();
  assert.deepEqual(
    write(api, "PUT", "/articles/40", "Webhooks"),
    response(201, { Location: "/articles/40", ETag: '"v1"' }, "Webhooks"),
  );
  assert.equal(write(api, "POST", "/articles", "Versioning").headers["Location"], "/articles/41");
});

test("deleted ids are not used again", () => {
  const api = seeded();
  write(api, "DELETE", "/articles/2");
  assert.equal(write(api, "POST", "/articles", "New").headers["Location"], "/articles/3");
});

test("an article may keep its own title but not take another", () => {
  const api = seeded();
  assert.equal(write(api, "PATCH", "/articles/2", "idempotency").status, 200);
  assert.deepEqual(write(api, "PUT", "/articles/2", "Status Codes"), response(409));
  assert.deepEqual(write(api, "PUT", "/articles/2", " "), response(422));
});

test("DELETE is 204, then 404", () => {
  const api = seeded();
  assert.deepEqual(write(api, "DELETE", "/articles/2"), response(204));
  assert.deepEqual(read(api, "/articles/2"), response(404));
  assert.deepEqual(write(api, "DELETE", "/articles/2"), response(404));
});

test("a stale If-Match is 412 and changes nothing", () => {
  const api = seeded();
  write(api, "PUT", "/articles/1", "Second version");
  assert.deepEqual(write(api, "PUT", "/articles/1", "Lost update", '"v1"'), response(412));
  assert.equal(read(api, "/articles/1").body, "Second version");
  const fresh = write(api, "PATCH", "/articles/1", "Third version", '"v2"');
  assert.deepEqual(fresh, response(200, { ETag: '"v3"' }, "Third version"));
});

test("If-Match guards deletes and creations", () => {
  const api = seeded();
  assert.deepEqual(write(api, "DELETE", "/articles/1", undefined, '"v9"'), response(412));
  assert.deepEqual(write(api, "PUT", "/articles/50", "New", '"v1"'), response(412));
  assert.deepEqual(write(api, "PATCH", "/articles/50", "New", '"v1"'), response(404));
  assert.deepEqual(write(api, "DELETE", "/articles/1", undefined, '"v1"'), response(204));
});
