import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { DocumentStore } from "../documents.ts";
import { serve } from "./client.ts";

test("a document comes with an ETag", async (t) => {
  const send = await serve(t, createApi(new DocumentStore()));
  const { status, headers } = await send("GET", "/documents/readme");
  assert.equal(status, 200);
  assert.ok(headers.has("ETag"));
});

test("the same ETag back is a 304", async (t) => {
  const send = await serve(t, createApi(new DocumentStore()));
  const etag = (await send("GET", "/documents/license")).headers.get("ETag") ?? "none";
  const again = await send("GET", "/documents/license", undefined, { "If-None-Match": etag });
  assert.equal(again.status, 304);
});
