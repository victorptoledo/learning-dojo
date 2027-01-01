import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { Tracker } from "../tracker.ts";
import { serve } from "./client.ts";

test("an issue is created in a project", async (t) => {
  const send = await serve(t, createApi(new Tracker()));
  assert.equal((await send("POST", "/projects", { key: "VIS", name: "Visible" })).status, 201);
  const issue = await send("POST", "/projects/VIS/issues", { title: "hello" });
  assert.equal(issue.status, 201);
  assert.equal(issue.json.key, "VIS-1");
});
