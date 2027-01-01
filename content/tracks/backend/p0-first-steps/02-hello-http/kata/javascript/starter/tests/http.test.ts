import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { ArticleStore } from "../articles.ts";
import { serve } from "./client.ts";

test("an article has an ETag", async (t) => {
  const send = await serve(t, createApi(new ArticleStore()));
  const { status, headers } = await send("GET", "/articles/1");
  assert.equal(status, 200);
  assert.ok(headers.has("ETag"));
});
