import assert from "node:assert/strict";
import { test } from "node:test";
import { evaluate, type Flag, fnv1a, staleFlags, validateFlag } from "../release.ts";

const CHECKOUT: Flag = {
  key: "new-checkout",
  enabled: true,
  off: "off",
  rules: [
    { attribute: "email", in: ["qa@shop.test"], variant: "on" },
    { attribute: "plan", in: ["beta", "staff"], variant: "beta" },
  ],
  rollout: { on: 30 },
  updatedAt: "2026-03-01",
};

test("FNV-1a gives the same bucket everywhere", () => {
  assert.equal(fnv1a(""), 0x811c9dc5);
  assert.equal(fnv1a("a"), 0xe40c292c);
  assert.equal(fnv1a("foobar"), 0xbf9cf968);
});

test("targeting rules come first, in order", () => {
  assert.equal(evaluate(CHECKOUT, { id: "bob", email: "qa@shop.test", plan: "beta" }), "on");
  assert.equal(evaluate(CHECKOUT, { id: "bob", plan: "staff" }), "beta");
});

test("then a stable percentage rollout", () => {
  assert.equal(fnv1a("new-checkout:ana") % 100, 60);
  assert.equal(evaluate(CHECKOUT, { id: "ana" }), "off");
  assert.equal(evaluate(CHECKOUT, { id: "carla" }), "on");
  assert.equal(evaluate(CHECKOUT, { id: "fay" }), "on");
  assert.equal(evaluate(CHECKOUT, { id: "bob" }), "off");
  const split: Flag = { ...CHECKOUT, rules: [], rollout: { a: 50, b: 50 } };
  assert.equal(evaluate(split, { id: "ana" }), "b");
  assert.equal(evaluate(split, { id: "carla" }), "a");
  let on = 0;
  for (let i = 0; i < 2000; i++) if (evaluate(CHECKOUT, { id: `user-${i}` }) === "on") on++;
  assert.ok(on > 500 && on < 700, `about 30% on, got ${on}`);
});

test("the kill switch wins over everything", () => {
  const killed = { ...CHECKOUT, enabled: false };
  assert.equal(evaluate(killed, { id: "carla" }), "off");
  assert.equal(evaluate(killed, { id: "bob", email: "qa@shop.test" }), "off");
});

test("a rollout must make sense", () => {
  assert.deepEqual(validateFlag(CHECKOUT), []);
  assert.deepEqual(validateFlag({ ...CHECKOUT, rollout: { a: 60, b: 50 } }), ["new-checkout: rollout adds up to 110%"]);
  assert.deepEqual(validateFlag({ ...CHECKOUT, rollout: { a: -5, b: 2.5 } }), ["new-checkout: percentages are whole and positive"]);
});

test("flags that have finished their job are debt", () => {
  const flags: Flag[] = [
    { ...CHECKOUT, key: "z-done", rules: [], rollout: { on: 100 }, updatedAt: "2026-01-10" },
    { ...CHECKOUT, key: "a-dead", enabled: false, updatedAt: "2026-01-01" },
    { ...CHECKOUT, key: "m-young", rules: [], rollout: { on: 100 }, updatedAt: "2026-03-20" },
    { ...CHECKOUT, key: "m-partial", updatedAt: "2025-12-01" },
    { ...CHECKOUT, key: "m-targeted", rollout: { on: 100 }, updatedAt: "2025-12-01" },
  ];
  assert.deepEqual(staleFlags(flags, "2026-03-31", 30), [
    "a-dead: off since 2026-01-01, remove the flag and its code",
    "z-done: on for everyone since 2026-01-10, make it the code",
  ]);
});
