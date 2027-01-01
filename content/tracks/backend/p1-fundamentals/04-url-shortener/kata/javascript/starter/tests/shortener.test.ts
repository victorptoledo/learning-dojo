import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { Shortener } from "../shortener.ts";
import { serve } from "./client.ts";

test("a short link redirects", async (t) => {
  const send = await serve(t, createApi(new Shortener()));
  const created = await send("POST", "/links", { url: "https://example.com" });
  assert.equal(created.status, 201);
  assert.equal((await send("GET", `/${created.json.code}`)).status, 302);
});
