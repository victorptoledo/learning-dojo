import assert from "node:assert/strict";
import { test } from "node:test";
import { askJson, AskError, type AskProblem } from "../ask-json.ts";

const node = process.execPath;

function problem(kind: AskProblem, message: string) {
  return (error: unknown) => {
    assert.ok(error instanceof AskError, String(error));
    assert.deepEqual({ kind: error.kind, message: error.message }, { kind, message });
    return true;
  };
}

test("arguments reach the program as they are", async () => {
  const strange = ["a b", "$(whoami)", "; echo hi", '"', "*"];
  const code = "console.log(JSON.stringify(process.argv.slice(1)))";
  assert.deepEqual(await askJson(node, ["-e", code, "--", ...strange]), strange);
});

test("a program that does not exist", async () => {
  await assert.rejects(askJson("no-such-tool-42", []), problem("missing", "no-such-tool-42 is not installed"));
});

test("a program that fails, with the last line of its stderr", async () => {
  const code = 'console.error("warning: old file\\n\\nno such video \\n"); process.exit(4)';
  await assert.rejects(askJson(node, ["-e", code]), problem("failed", `${node} failed with code 4: no such video`));
});

test("a program that prints something else", async () => {
  await assert.rejects(askJson(node, ["-e", 'console.log("hello")']), problem("not-json", `${node} did not print JSON`));
});

test("a stuck program that ignores SIGTERM", async () => {
  const code = 'process.on("SIGTERM", () => {}); setInterval(() => {}, 1000)';
  const start = performance.now();
  await assert.rejects(
    askJson(node, ["-e", code], { timeoutMs: 600 }),
    problem("timeout", `${node} took longer than 600 ms`),
  );
  assert.ok(performance.now() - start < 4000);
});

test("a program that reads stdin sees its end", async () => {
  const code = 'let n = 0; process.stdin.on("data", () => n++).on("end", () => console.log(n))';
  assert.equal(await askJson(node, ["-e", code], { timeoutMs: 4000 }), 0);
});
