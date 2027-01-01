import assert from "node:assert/strict";
import { test } from "node:test";
import { Cidr } from "../cidr.ts";
import { resolve } from "../forwarding.ts";
import { Settings } from "../settings.ts";

test("defaults apply when only the database is set", () => {
  const settings = Settings.fromEnv({ DATABASE_URL: "postgres://shop@db:5432/shop" });
  assert.equal(settings.port, 8080);
  assert.equal(settings.logLevel, "INFO");
});

test("the client is the address before the trusted proxy", () => {
  const headers = new Headers({
    Host: "internal:8080",
    "X-Forwarded-For": "203.0.113.7",
    "X-Forwarded-Proto": "https",
    "X-Forwarded-Host": "shop.example.com",
  });
  const client = resolve("10.0.0.5", headers, [Cidr.parse("10.0.0.0/8")]);
  assert.deepEqual(client, { ip: "203.0.113.7", scheme: "https", host: "shop.example.com" });
});
