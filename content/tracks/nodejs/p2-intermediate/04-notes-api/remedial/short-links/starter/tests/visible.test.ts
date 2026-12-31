import assert from "node:assert/strict";
import type { AddressInfo } from "node:net";
import { test } from "node:test";
import { createApp } from "../app.ts";

test("shortens an address and redirects to it", async () => {
  const server = createApp(() => "abc");
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  try {
    const base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
    const made = await fetch(base, { method: "POST", body: "https://example.com/a/long/page" });
    assert.equal(made.status, 201);
    assert.equal(await made.text(), "/abc\n");
    const found = await fetch(`${base}/abc`, { redirect: "manual" });
    assert.equal(found.status, 302);
    assert.equal(found.headers.get("location"), "https://example.com/a/long/page");
  } finally {
    server.closeAllConnections();
    server.close();
  }
});
