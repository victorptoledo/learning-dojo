import assert from "node:assert/strict";
import { test } from "node:test";
import { ConfigError, checkReadiness, describeConfig, type FieldSpec, loadConfig } from "../live.ts";

const SPEC: Record<string, FieldSpec> = {
  PORT: { type: "int", default: "8080" },
  DATABASE_URL: { type: "url", required: true, secret: true },
  DEBUG: { type: "bool", default: "false" },
  REGION: { type: "string", required: true },
  SENTRY_DSN: { type: "url" },
};

test("settings come from the environment, typed, with defaults", () => {
  const config = loadConfig(SPEC, { DATABASE_URL: "https://db.internal:5432", REGION: "eu-west-1", DEBUG: "1", UNRELATED: "x" });
  assert.deepEqual(config, { DATABASE_URL: "https://db.internal:5432", DEBUG: true, PORT: 8080, REGION: "eu-west-1" });
  assert.deepEqual(loadConfig(SPEC, { DATABASE_URL: "http://db", REGION: "x", PORT: "3000", DEBUG: "FALSE" }).PORT, 3000);
});

test("every problem is reported at once", () => {
  try {
    loadConfig(SPEC, { PORT: "eighty", DEBUG: "maybe", REGION: "", SENTRY_DSN: "ftp://x" });
    assert.fail("expected a ConfigError");
  } catch (error) {
    assert.ok(error instanceof ConfigError);
    assert.deepEqual(error.problems, [
      "DATABASE_URL: missing",
      "DEBUG: not a boolean: maybe",
      "PORT: not an integer: eighty",
      "REGION: missing",
      "SENTRY_DSN: not a URL: ftp://x",
    ]);
  }
  assert.throws(() => loadConfig({ A: { type: "url", required: true } }, { A: "not a url" }), /A: not a URL: not a url/);
});

test("secrets never reach the logs", () => {
  const config = loadConfig(SPEC, { DATABASE_URL: "https://user:pw@db", REGION: "eu" });
  assert.deepEqual(describeConfig(SPEC, config), ["DATABASE_URL=***", "DEBUG=false", "PORT=8080", "REGION=eu"]);
});

test("readiness runs every check, with a timeout each", async () => {
  const started = Date.now();
  const result = await checkReadiness(
    {
      database: async () => {},
      cache: async () => {
        throw new Error("connection refused");
      },
      search: () => new Promise((resolve) => setTimeout(resolve, 1_500)),
    },
    100,
  );
  assert.deepEqual(result, { ready: false, checks: { cache: "failed: connection refused", database: "ok", search: "timeout" } });
  assert.ok(Date.now() - started < 1_000, "the checks ran one after another or the timeout did not stop the wait");
});

test("ready when every check passes", async () => {
  assert.deepEqual(await checkReadiness({ a: async () => {}, b: async () => {} }, 100), { ready: true, checks: { a: "ok", b: "ok" } });
  assert.deepEqual(await checkReadiness({}, 100), { ready: true, checks: {} });
});
