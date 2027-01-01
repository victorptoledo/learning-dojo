import assert from "node:assert/strict";
import { test } from "node:test";
import { spawnSync } from "node:child_process";
import { cpSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const KATA = join(import.meta.dirname, "..");

/** Runs your tests in a folder of their own, with `pricing.ts` replaced. */
function runYourTests(pricing: string, bug = ""): { tests: number; failures: number } {
  const folder = mkdtempSync(join(tmpdir(), "sharpener-"));
  try {
    writeFileSync(join(folder, "package.json"), '{ "type": "module" }');
    cpSync(join(KATA, "cart.ts"), join(folder, "cart.ts"));
    cpSync(join(KATA, pricing), join(folder, "pricing.ts"));
    cpSync(join(KATA, "tests/pricing.test.ts"), join(folder, "tests/pricing.test.ts"));
    // Without NODE_TEST_CONTEXT, so that this is a test run of its own.
    const { NODE_TEST_CONTEXT: _, ...env } = process.env;
    const { stdout } = spawnSync(process.execPath, ["--test", "--test-reporter=tap", "tests/pricing.test.ts"], {
      cwd: folder,
      env: { ...env, PRICING_BUG: bug },
      encoding: "utf8",
      timeout: 9_000,
    });
    const count = (name: string) => Number(new RegExp(`^# ${name} (\\d+)$`, "m").exec(stdout)?.[1] ?? 0);
    const tests = count("tests");
    assert.ok(tests > 0, `your tests did not run:\n${stdout}`);
    return { tests, failures: tests - count("pass") };
  } finally {
    rmSync(folder, { recursive: true, force: true });
  }
}

test("your tests pass against the real rules", () => {
  assert.equal(runYourTests("pricing.ts").failures, 0, "a test fails against the correct implementation");
});

test("you wrote at least six tests", () => {
  const { tests } = runYourTests("pricing.ts");
  assert.ok(tests >= 6, `found ${tests} tests`);
});

const MUTANTS = {
  "bulk-boundary": "exactly 10 units",
  "unit-rounding": "a bulk line whose unit price is not a multiple of 10",
  "quantity-zero": "a line with 0 units",
  "quantity-101": "a line with 101 units",
  "empty-cart": "no lines at all",
  "coupon-boundary": "a subtotal of exactly 5 000 with SAVE5",
  "unknown-coupon": "a coupon that does not exist",
  "gold-before-coupon": "a GOLD order just above 5 000 with SAVE5",
  "gold-rounding": "a GOLD amount whose 95 % ends in .5 or more",
  "shipping-boundary": "an amount of exactly 3 000",
};

for (const [bug, hint] of Object.entries(MUTANTS)) {
  test(`kills the ${bug} mutant`, () => {
    const { failures } = runYourTests("tests/mutantPricing.ts", bug);
    assert.ok(failures > 0, `mutant '${bug}' survived: no test failed. Hint: ${hint}`);
  });
}
