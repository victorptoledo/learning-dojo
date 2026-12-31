import assert from "node:assert/strict";
import { setTimeout as sleep } from "node:timers/promises";
import { describe, test } from "node:test";
import { closeAll, createAudit, type Resource } from "../closing.ts";

describe("createAudit", () => {
  test("outside every runAs it is the system", () => {
    const lines: string[] = [];
    const audit = createAudit((line) => lines.push(line));
    audit.log("start");
    audit.runAs("ana", () => audit.log("login"));
    audit.log("stop");
    assert.deepEqual(lines, ["system: start", "ana: login", "system: stop"]);
  });

  test("returns the result, and an inner user ends with its block", async () => {
    const lines: string[] = [];
    const audit = createAudit((line) => lines.push(line));
    const result = await audit.runAs("ana", async () => {
      await audit.runAs("root", async () => {
        await sleep(1);
        audit.log("reset");
      });
      audit.log("done");
      return 42;
    });
    assert.equal(result, 42);
    assert.deepEqual(lines, ["root: reset", "ana: done"]);
  });

  test("two audits do not share their user", () => {
    const lines: string[] = [];
    const one = createAudit((line) => lines.push(line));
    const two = createAudit((line) => lines.push(line));
    one.runAs("ana", () => two.log("x"));
    assert.deepEqual(lines, ["system: x"]);
  });
});

describe("closeAll", () => {
  test("closes in reverse order, one after another", async () => {
    const seen: string[] = [];
    const slow = (name: string): Resource => ({
      name,
      async close() {
        seen.push(`${name} starts`);
        await sleep(5);
        seen.push(`${name} ends`);
      },
    });
    const results = await closeAll([slow("db"), slow("server")], 1000);
    assert.deepEqual(seen, ["server starts", "server ends", "db starts", "db ends"]);
    assert.deepEqual(results, [{ name: "server", ok: true }, { name: "db", ok: true }]);
  });

  test("a failure does not stop the others", async () => {
    const results = await closeAll(
      [
        { name: "log", close() {} },
        { name: "cache", close: () => Promise.reject(new Error("not connected")) },
        {
          name: "queue",
          close() {
            throw new Error("already closed");
          },
        },
      ],
      1000,
    );
    assert.deepEqual(results, [
      { name: "queue", ok: false, reason: "already closed" },
      { name: "cache", ok: false, reason: "not connected" },
      { name: "log", ok: true },
    ]);
  });

  test("a stuck resource is given up after the timeout", async () => {
    const results = await closeAll(
      [{ name: "db", close() {} }, { name: "stuck", close: () => new Promise<void>(() => {}) }],
      20,
    );
    assert.deepEqual(results, [{ name: "stuck", ok: false, reason: "timed out after 20 ms" }, { name: "db", ok: true }]);
  });

  test("leaves no timer behind", async () => {
    const timers = () => process.getActiveResourcesInfo().filter((name) => name === "Timeout").length;
    const before = timers();
    await closeAll([{ name: "db", close() {} }], 60_000);
    assert.equal(timers(), before);
  });
});
