import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { Tracker } from "../tracker.ts";
import { serve } from "./client.ts";

const ISSUE = "/projects/DOJO/issues/1";

/** A tracker with an empty project DOJO. */
async function start(t: TestContext) {
  const send = await serve(t, createApi(new Tracker()));
  const get = (path: string) => send("GET", path);
  const addProject = (key: string, name = "A project") => send("POST", "/projects", { key, name });
  const addIssue = (title = "fix it", fields = {}, key = "DOJO") =>
    send("POST", `/projects/${key}/issues`, { title, ...fields });
  const patch = (path: string, ifMatch: string | null, changes: unknown) =>
    send("PATCH", path, changes, {
      "Content-Type": "application/merge-patch+json",
      ...(ifMatch === null ? {} : { "If-Match": ifMatch }),
    });
  assert.equal((await addProject("DOJO")).status, 201);
  return { get, addProject, addIssue, patch };
}

test("issues are numbered per project", async (t) => {
  const { addProject, addIssue } = await start(t);
  await addProject("BETA");
  const first = await addIssue();
  assert.equal(first.status, 201);
  assert.match(first.headers.get("Location") ?? "", /\/projects\/DOJO\/issues\/1$/);
  assert.equal(first.json.key, "DOJO-1");
  assert.equal((await addIssue()).json.number, 2);
  assert.equal((await addIssue("other", {}, "BETA")).json.key, "BETA-1");
});

test("projects and issues are validated", async (t) => {
  const { addProject, addIssue } = await start(t);
  assert.equal((await addProject("lower")).status, 400);
  assert.equal((await addProject("OK", " ")).status, 400);
  assert.equal((await addProject("DOJO")).status, 409);
  assert.equal((await addIssue(" ")).status, 400);
  assert.equal((await addIssue("x".repeat(201))).status, 400);
  assert.equal((await addIssue("t", {}, "NOPE")).status, 404);
});

test("an issue has its version as ETag", async (t) => {
  const { get, addIssue } = await start(t);
  assert.equal((await addIssue()).headers.get("ETag"), '"0"');
  const read = await get(ISSUE);
  assert.equal(read.status, 200);
  assert.equal(read.headers.get("ETag"), '"0"');
  assert.equal(read.json.status, "OPEN");
  const missing = await get("/projects/DOJO/issues/9");
  assert.equal(missing.status, 404);
  assert.equal(missing.json.detail, "issue DOJO-9 not found");
  assert.equal((await get("/projects/DOJO/issues/0")).status, 404);
});

test("PATCH needs If-Match and refuses stale versions", async (t) => {
  const { get, addIssue, patch } = await start(t);
  await addIssue();
  assert.equal((await patch(ISSUE, null, { status: "DONE" })).status, 428);
  const changed = await patch(ISSUE, '"0"', { status: "IN_PROGRESS" });
  assert.equal(changed.status, 200);
  assert.equal(changed.headers.get("ETag"), '"1"');
  assert.equal(changed.json.status, "IN_PROGRESS");
  const stale = await patch(ISSUE, '"0"', { status: "DONE" });
  assert.equal(stale.status, 412);
  assert.equal(stale.json.detail, "the issue changed; its version is now 1");
  assert.equal((await patch(ISSUE, '"one"', { status: "DONE" })).status, 412);
  assert.equal((await get(ISSUE)).json.status, "IN_PROGRESS");
});

test("a merge patch sets the fields that are there, and null clears", async (t) => {
  const { addIssue, patch } = await start(t);
  await addIssue("patch me", { assignee: "ada" });
  const { title, assignee, status } = (await patch(ISSUE, '"0"', { title: "patched" })).json;
  assert.deepEqual([title, assignee, status], ["patched", "ada", "OPEN"]);
  const cleared = await patch(ISSUE, '"1"', { assignee: null });
  assert.equal(cleared.status, 200);
  assert.equal(cleared.json.assignee ?? null, null);
  assert.equal(cleared.json.title, "patched");
});

test("bad patches are 400 and change nothing", async (t) => {
  const { get, addIssue, patch } = await start(t);
  await addIssue();
  const bad = [
    { status: "LATER" },
    { number: 7 },
    { title: "" },
    { title: null },
    { title: "kept out", version: 3 },
    ["title"],
  ];
  for (const changes of bad) {
    assert.equal((await patch(ISSUE, '"0"', changes)).status, 400, JSON.stringify(changes));
  }
  const read = await get(ISSUE);
  assert.equal(read.headers.get("ETag"), '"0"');
  assert.equal(read.json.title, "fix it");
});

test("lists are filtered, paginated and sorted by number", async (t) => {
  const { get, addIssue, patch } = await start(t);
  for (const assignee of ["ada", "linus", "ada", "ada"]) await addIssue("t", { assignee });
  await patch("/projects/DOJO/issues/4", '"0"', { status: "DONE" });
  const found = (await get("/projects/DOJO/issues?assignee=ada&status=OPEN")).json;
  assert.equal(found.total, 2);
  assert.deepEqual(
    found.items.map((issue: { key: string }) => issue.key),
    ["DOJO-1", "DOJO-3"],
  );
  const second = (await get("/projects/DOJO/issues?page=1&size=3")).json;
  assert.equal(second.items.length, 1);
  assert.equal(second.items[0].number, 4);
  assert.deepEqual([second.page, second.size, second.total], [1, 3, 4]);
});

test("out of range pages and unknown filters are 400", async (t) => {
  const { get } = await start(t);
  for (const query of ["size=51", "size=0", "page=-1", "page=x", "status=SOMEDAY"]) {
    assert.equal((await get(`/projects/DOJO/issues?${query}`)).status, 400, query);
  }
  assert.equal((await get("/projects/NOPE/issues")).status, 404);
});

test("concurrent requests get different numbers, and one patch wins", async (t) => {
  const { addIssue, patch } = await start(t);
  const created = await Promise.all(Array.from({ length: 40 }, () => addIssue()));
  const numbers = created.map(({ json }): number => json.number).sort((a, b) => a - b);
  assert.deepEqual(numbers, Array.from({ length: 40 }, (_, i) => i + 1));
  const answers = await Promise.all(
    Array.from({ length: 8 }, (_, i) => patch(ISSUE, '"0"', { title: `edit ${i}` })),
  );
  assert.deepEqual(answers.map(({ status }) => status).sort(), [200, ...Array(7).fill(412)]);
});
