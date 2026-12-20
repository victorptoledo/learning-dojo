import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import { describe, test } from "node:test";
import { setTimeout as sleep } from "node:timers/promises";
import { escapeRegExp, openFile, tempDir, withResources } from "../cleanup.ts";

describe("withResources", () => {
  test("returns the result and runs the cleanups in reverse, one at a time", async () => {
    const log: string[] = [];
    const result = await withResources(async (defer) => {
      defer(async () => {
        await sleep(20);
        log.push("a");
      });
      defer(async () => {
        await sleep(5);
        log.push("b");
      });
      defer(() => log.push("c"));
      return "done";
    });
    assert.equal(result, "done");
    assert.deepEqual(log, ["c", "b", "a"]);
  });

  test("rethrows the same error when only fn fails, after the cleanups", async () => {
    const boom = new Error("boom");
    const log: string[] = [];
    await assert.rejects(
      withResources(async (defer) => {
        defer(() => log.push("cleaned"));
        throw boom;
      }),
      (error) => error === boom,
    );
    assert.deepEqual(log, ["cleaned"]);
  });

  test("runs every cleanup and reports all failures with AggregateError", async () => {
    const boom = new Error("boom");
    const first = new Error("first cleanup");
    const second = new Error("second cleanup");
    const log: string[] = [];
    await assert.rejects(
      withResources(async (defer) => {
        defer(() => {
          throw first;
        });
        defer(() => log.push("middle"));
        defer(async () => {
          throw second;
        });
        throw boom;
      }),
      (error) => {
        assert.ok(error instanceof AggregateError);
        assert.equal(error.message, "cleanup failed");
        assert.deepEqual(error.errors, [boom, second, first]);
        return true;
      },
    );
    assert.deepEqual(log, ["middle"]);
  });

  test("a cleanup failure after a success is an AggregateError too", async () => {
    const oops = new Error("oops");
    await assert.rejects(
      withResources(async (defer) => {
        defer(() => {
          throw oops;
        });
        return 1;
      }),
      (error) => error instanceof AggregateError && error.errors.length === 1 && error.errors[0] === oops,
    );
  });

  test("keeps a thrown undefined", async () => {
    await assert.rejects(
      withResources(async () => {
        throw undefined;
      }),
      (error) => error === undefined,
    );
  });
});

describe("files and folders", () => {
  test("tempDir and openFile are released in order", async () => {
    let folder = "";
    let handleClosed = false;
    const text = await withResources(async (defer) => {
      folder = await tempDir("dojo-", defer);
      const path = join(folder, "notes.txt");
      const handle = await openFile(path, "w+", defer);
      defer(() => {
        handleClosed = true;
      });
      await handle.writeFile("hello");
      return readFile(path, "utf8");
    });
    assert.equal(text, "hello");
    assert.ok(handleClosed);
    assert.ok(folder.length > 0);
    assert.equal(existsSync(folder), false, "the folder is removed after the handle is closed");
  });

  test("the folder is removed even when the work fails", async () => {
    let folder = "";
    await assert.rejects(
      withResources(async (defer) => {
        folder = await tempDir("dojo-", defer);
        throw new Error("build failed");
      }),
      /build failed/,
    );
    assert.equal(existsSync(folder), false);
  });
});

describe("escapeRegExp", () => {
  const samples = ["a.b", "1+1=2", "(x)", "[a-z]", "{1,2}", "a|b", "^start$", "back\\slash", "path/to?q=*", "plain"];
  for (const sample of samples) {
    test(`matches ${sample} literally`, () => {
      for (const flags of ["", "u", "v"]) {
        const pattern = new RegExp(`^${escapeRegExp(sample)}$`, flags);
        assert.ok(pattern.test(sample), `${sample} with flags "${flags}"`);
      }
    });
  }

  test("does not match look-alikes", () => {
    assert.equal(new RegExp(`^${escapeRegExp("a.b")}$`).test("axb"), false);
    assert.equal(new RegExp(`^${escapeRegExp("a*")}$`).test("aaa"), false);
  });
});

describe("structure", () => {
  const source = readFileSync("cleanup.ts", "utf8")
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/\/\/.*$/gm, "");

  test("structure: no using or disposable stacks", () => {
    assert.doesNotMatch(source, /\b(await\s+)?using\s+[A-Za-z_$]/, "using is Node.js 24: use try/finally");
    assert.doesNotMatch(source, /DisposableStack|SuppressedError|Symbol\.(async)?[dD]ispose/, "these are Node.js 24");
  });

  test("structure: no RegExp.escape", () => {
    assert.doesNotMatch(source, /RegExp\.escape/, "RegExp.escape is Node.js 24");
  });
});
