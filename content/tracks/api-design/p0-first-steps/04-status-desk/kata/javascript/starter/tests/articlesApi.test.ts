import assert from "node:assert/strict";
import { test } from "node:test";
import { response } from "../messages.ts";
import { ArticlesApi } from "../articlesApi.ts";

test("reads an article", () => {
  const api = new ArticlesApi();
  api.seed(1, "Status codes");
  assert.deepEqual(
    api.handle({ method: "GET", path: "/articles/1", token: "reader" }),
    response(200, { ETag: '"v1"' }, "Status codes"),
  );
});

test("asks for credentials", () => {
  assert.deepEqual(
    new ArticlesApi().handle({ method: "GET", path: "/articles" }),
    response(401, { "WWW-Authenticate": "Bearer" }),
  );
});
