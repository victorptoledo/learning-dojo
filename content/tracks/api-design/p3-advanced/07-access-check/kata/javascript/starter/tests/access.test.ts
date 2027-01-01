import assert from "node:assert/strict";
import { test } from "node:test";
import { redact } from "../pii.ts";
import { Rbac } from "../rbac.ts";

test("an editor can read", () => {
  const rbac = new Rbac({ viewer: ["documents:read"], editor: ["documents:write"] }, { editor: ["viewer"] });
  assert.equal(rbac.allows(["editor"], "documents:read"), true);
});

test("an email is masked without the scope", () => {
  assert.deepEqual(redact({ email: "ana@example.com" }, { email: "EMAIL" }, []), { email: "a***@example.com" });
});
