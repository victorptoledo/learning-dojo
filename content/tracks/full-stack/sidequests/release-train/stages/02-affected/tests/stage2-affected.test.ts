import assert from "node:assert/strict";
import { test } from "node:test";
import { affected, buildOrder, checkBoundaries, owner, type Workspace } from "../release.ts";

const REPO: Workspace[] = [
  { name: "@shop/web", dir: "apps/web", tags: ["type:app", "scope:shop"], dependsOn: ["@shop/ui", "@shop/contracts"] },
  { name: "@shop/api", dir: "apps/api", tags: ["type:app", "scope:shop"], dependsOn: ["@shop/contracts", "@shop/db"] },
  { name: "@shop/admin", dir: "apps/web/admin", tags: ["type:app", "scope:back-office"], dependsOn: ["@shop/ui"] },
  { name: "@shop/ui", dir: "packages/ui", tags: ["type:ui", "scope:shared"], dependsOn: [] },
  { name: "@shop/contracts", dir: "packages/contracts", tags: ["type:lib", "scope:shared"], dependsOn: [] },
  { name: "@shop/db", dir: "packages/db", tags: ["type:lib", "scope:shop"], dependsOn: ["@shop/contracts"] },
];

const GLOBAL = ["package-lock.json", "tsconfig.base.json"];

test("a file belongs to the workspace with the longest matching folder", () => {
  assert.equal(owner(REPO, "apps/web/src/page.tsx"), "@shop/web");
  assert.equal(owner(REPO, "apps/web/admin/src/users.tsx"), "@shop/admin");
  assert.equal(owner(REPO, "apps/webhooks/index.ts"), null);
  assert.equal(owner(REPO, "docs/adr/0001.md"), null);
});

test("the build order puts dependencies first, then names in order", () => {
  assert.deepEqual(buildOrder(REPO), ["@shop/ui", "@shop/admin", "@shop/contracts", "@shop/db", "@shop/api", "@shop/web"]);
  assert.deepEqual(buildOrder([]), []);
});

test("a cycle is named", () => {
  const cyclic: Workspace[] = [
    { name: "a", dir: "a", tags: [], dependsOn: ["b"] },
    { name: "b", dir: "b", tags: [], dependsOn: ["c"] },
    { name: "c", dir: "c", tags: [], dependsOn: ["a"] },
  ];
  assert.throws(() => buildOrder(cyclic), { message: "dependency cycle: a -> b -> c -> a" });
});

test("only what a change can break is built and tested", () => {
  assert.deepEqual(affected(REPO, ["packages/contracts/src/order.ts"], GLOBAL), ["@shop/contracts", "@shop/db", "@shop/api", "@shop/web"]);
  assert.deepEqual(affected(REPO, ["packages/ui/button.tsx", "docs/README.md"], GLOBAL), ["@shop/ui", "@shop/admin", "@shop/web"]);
  assert.deepEqual(affected(REPO, ["apps/web/admin/src/users.tsx"], GLOBAL), ["@shop/admin"]);
  assert.deepEqual(affected(REPO, ["docs/README.md"], GLOBAL), []);
  assert.deepEqual(affected(REPO, ["apps/api/x.ts", "package-lock.json"], GLOBAL), buildOrder(REPO));
});

test("boundaries keep the monorepo from becoming one ball of mud", () => {
  const rules = [
    { from: "type:lib", allow: ["type:lib"] },
    { from: "type:ui", allow: ["type:ui", "type:lib"] },
    { from: "scope:shared", allow: ["scope:shared"] },
  ];
  assert.deepEqual(checkBoundaries(REPO, rules), []);
  const broken: Workspace[] = [
    ...REPO.filter((ws) => ws.name !== "@shop/ui" && ws.name !== "@shop/contracts"),
    { name: "@shop/ui", dir: "packages/ui", tags: ["type:ui", "scope:shared"], dependsOn: ["@shop/db", "@shop/web"] },
    { name: "@shop/contracts", dir: "packages/contracts", tags: ["type:lib", "scope:shared"], dependsOn: ["zod-shapes"] },
  ];
  assert.deepEqual(checkBoundaries(broken, rules), [
    "@shop/contracts depends on zod-shapes, which is not in the workspace",
    "@shop/ui (scope:shared) may not depend on @shop/db (type:lib, scope:shop)",
    "@shop/ui (scope:shared) may not depend on @shop/web (type:app, scope:shop)",
    "@shop/ui (type:ui) may not depend on @shop/web (type:app, scope:shop)",
  ]);
});
