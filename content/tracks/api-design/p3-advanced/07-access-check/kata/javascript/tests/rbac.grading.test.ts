import assert from "node:assert/strict";
import { test } from "node:test";
import { Rbac } from "../rbac.ts";

const rbac = () =>
  new Rbac(
    {
      viewer: ["documents:read"],
      editor: ["documents:write"],
      admin: ["users:manage", "documents:*"],
      auditor: ["audit:read"],
    },
    { editor: ["viewer"], admin: ["editor"] },
  );

test("roles inherit transitively", () => {
  assert.equal(rbac().allows(["editor"], "documents:read"), true);
  assert.equal(rbac().allows(["admin"], "documents:read"), true);
  assert.equal(rbac().allows(["viewer"], "documents:write"), false);
});

test("a wildcard grants every action on its type only", () => {
  assert.equal(rbac().allows(["admin"], "documents:delete"), true);
  assert.equal(rbac().allows(["admin"], "audit:read"), false);
  assert.equal(rbac().allows(["admin"], "documentsx:read"), false);
});

test("any of several roles is enough, and unknown roles grant nothing", () => {
  assert.equal(rbac().allows(["viewer", "auditor"], "audit:read"), true);
  assert.equal(rbac().allows(["intern"], "documents:read"), false);
  assert.equal(rbac().allows([], "documents:read"), false);
});

test("an inheritance cycle is refused", () => {
  assert.throws(() => new Rbac({ a: ["x:read"] }, { a: ["b"], b: ["c"], c: ["a"] }), RangeError);
});

test("a role reached by two paths is not a cycle", () => {
  const diamond = new Rbac({ base: ["x:read"] }, { top: ["left", "right"], left: ["base"], right: ["base"] });
  assert.equal(diamond.allows(["top"], "x:read"), true);
});
