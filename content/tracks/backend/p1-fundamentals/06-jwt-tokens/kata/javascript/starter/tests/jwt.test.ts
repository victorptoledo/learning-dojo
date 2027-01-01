import assert from "node:assert/strict";
import { test } from "node:test";
import { JwtService } from "../jwtService.ts";

test("verifies its own tokens", () => {
  const now = new Date("2026-11-14T10:00:00Z");
  const service = new JwtService(Buffer.from("a-secret-of-thirty-two-bytes-or-more"), () => now);
  assert.equal(service.verify(service.issue("ada", ["USER"], 300)).subject, "ada");
});
