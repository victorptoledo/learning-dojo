import assert from "node:assert/strict";
import { test } from "node:test";
import { BuildPlanner } from "../buildPlanner.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 5_000;
const SIZE = 200_000;

interface Spec {
  name: string;
  duration: number;
  deps: string[];
}

function planner(specs: Spec[]): BuildPlanner {
  const plan = new BuildPlanner();
  for (const { name, duration, deps } of specs) plan.addTask(name, duration, deps);
  return plan;
}

function shuffled<T>(random: (n: number) => number, items: T[]): T[] {
  const left = [...items];
  return items.map(() => left.splice(random(left.length), 1)[0]!);
}

/** In an acyclic graph, every task only depends on tasks created before it. */
function randomSpecs(random: (n: number) => number, size: number, acyclic: boolean): Spec[] {
  const names = shuffled(random, [..."abcdefghi"].slice(0, size).map((letter) => `t${letter}`));
  const specs = names.map((name, i) => ({
    name,
    duration: random(10),
    deps: names.filter((other, j) => other !== name && (!acyclic || j < i) && random(3) === 0),
  }));
  return shuffled(random, specs); // a dependency may be added later
}

// ---- slow references ----

function slowOrder(specs: Spec[]): string[] | undefined {
  const placed: string[] = [];
  while (placed.length < specs.length) {
    const ready = specs.filter((s) => !placed.includes(s.name) && s.deps.every((dep) => placed.includes(dep)));
    if (ready.length === 0) return undefined;
    placed.push(ready.map((s) => s.name).sort()[0]!);
  }
  return placed;
}

function slowFinish(specs: Spec[], name: string): number {
  const { duration, deps } = specs.find((s) => s.name === name)!;
  return duration + Math.max(0, ...deps.map((dep) => slowFinish(specs, dep)));
}

function slowCriticalPath(specs: Spec[]): string[] {
  const path: string[] = [];
  let candidates = specs.map((s) => s.name);
  while (candidates.length > 0) {
    const latest = Math.max(...candidates.map((name) => slowFinish(specs, name)));
    const best = candidates.filter((name) => slowFinish(specs, name) === latest).sort()[0]!;
    path.unshift(best);
    candidates = specs.find((s) => s.name === best)!.deps;
  }
  return path;
}

function slowAffected(specs: Spec[], task: string): string[] {
  const found = new Set([task]);
  for (let round = 0; round < specs.length; round++) {
    for (const { name, deps } of specs) if (deps.some((dep) => found.has(dep))) found.add(name);
  }
  found.delete(task);
  return [...found].sort();
}

// ---- small random graphs ----

test("acyclic graphs match the slow references", () => {
  const random = seeded(31);
  for (let round = 0; round < 300; round++) {
    const specs = randomSpecs(random, 1 + random(9), true);
    const plan = planner(specs);
    const context = JSON.stringify(specs);
    assert.deepEqual(plan.order(), slowOrder(specs), context);
    assert.equal(plan.findCycle(), undefined, context);
    for (const { name } of specs) {
      assert.equal(plan.earliestFinish(name), slowFinish(specs, name), `${name} in ${context}`);
      assert.deepEqual(plan.affectedBy(name), slowAffected(specs, name), `${name} in ${context}`);
    }
    assert.equal(plan.totalTime(), Math.max(...specs.map((s) => slowFinish(specs, s.name))));
    assert.deepEqual(plan.criticalPath(), slowCriticalPath(specs), context);
  }
});

test("cycles are found and block the other answers", () => {
  const random = seeded(32);
  let cyclic = 0;
  for (let round = 0; round < 300; round++) {
    const specs = randomSpecs(random, 2 + random(7), false);
    const plan = planner(specs);
    const context = JSON.stringify(specs);
    const cycle = plan.findCycle();
    if (slowOrder(specs)) {
      assert.equal(cycle, undefined, context);
      continue;
    }
    cyclic++;
    assert.ok(cycle && cycle.length >= 3, `a cycle needs at least two tasks: ${context}`);
    assert.equal(cycle[0], cycle.at(-1), "a cycle starts and ends with the same task");
    cycle.slice(1).forEach((dep, i) => {
      assert.ok(specs.find((s) => s.name === cycle[i])!.deps.includes(dep), `${cycle[i]} must depend on ${dep}`);
    });
    const first = specs[0]!.name;
    assert.throws(() => plan.order(), Error);
    assert.throws(() => plan.totalTime(), Error);
    assert.throws(() => plan.criticalPath(), Error);
    assert.throws(() => plan.earliestFinish(first), Error);
    assert.deepEqual(plan.affectedBy(first), slowAffected(specs, first), "a cycle does not matter here");
  }
  assert.ok(cyclic > 50, "the generator should produce cycles");
});

test("bad input and unknown tasks", () => {
  const plan = new BuildPlanner();
  assert.throws(() => plan.addTask(" ", 1), RangeError);
  assert.throws(() => plan.addTask("a", -1), RangeError);
  assert.throws(() => plan.addTask("a", 1, ["a"]), RangeError);
  assert.deepEqual([plan.order(), plan.totalTime(), plan.criticalPath()], [[], 0, []]);
  plan.addTask("a", 1, ["b", "b"]);
  assert.throws(() => plan.addTask("a", 1), RangeError);
  assert.throws(() => plan.order(), { name: "Error" }, "b is not known yet");
  assert.throws(() => plan.findCycle(), { name: "Error" });
  plan.addTask("b", 2);
  assert.deepEqual(plan.order(), ["b", "a"], "the answer changes after addTask");
  assert.equal(plan.earliestFinish("a"), 3);
  assert.throws(() => plan.earliestFinish("zzz"), RangeError);
  assert.throws(() => plan.affectedBy("zzz"), RangeError);
});

// ---- large builds ----

const nameOf = (i: number) => `t${String(i).padStart(6, "0")}`;
const names = Array.from({ length: SIZE }, (_, i) => nameOf(i));

test("a long chain added backwards", () => {
  within(LIMIT, () => {
    const plan = new BuildPlanner();
    for (let i = SIZE - 1; i >= 0; i--) plan.addTask(names[i]!, 1, names.slice(Math.max(i - 1, 0), i));
    assert.deepEqual(plan.order(), names);
    assert.equal(plan.findCycle(), undefined);
    assert.equal(plan.earliestFinish(names[SIZE - 1]!), SIZE);
    assert.equal(plan.totalTime(), SIZE);
    assert.equal(plan.criticalPath().length, SIZE);
    assert.equal(plan.affectedBy(names[0]!).length, SIZE - 1);
  });
});

test("a long cycle does not overflow the stack", () => {
  within(LIMIT, () => {
    const plan = new BuildPlanner();
    names.forEach((name, i) => plan.addTask(name, 1, [names[(i + 1) % SIZE]!]));
    assert.equal(plan.findCycle()?.length, SIZE + 1);
    assert.throws(() => plan.order(), Error);
  });
});

test("a ladder needs memoised finish times", () => {
  within(LIMIT, () => {
    const plan = new BuildPlanner();
    names.forEach((name, i) => plan.addTask(name, i % 3, names.slice(Math.max(i - 2, 0), i)));
    const expected = names.reduce((sum, _, i) => sum + (i % 3), 0);
    assert.equal(plan.earliestFinish(names[SIZE - 1]!), expected);
    assert.equal(plan.totalTime(), expected);
  });
});

test("a wide build is ordered quickly", () => {
  const random = seeded(33);
  const parents = names.map((_, i) => (i === 0 ? 0 : random(i)));
  within(LIMIT, () => {
    const plan = new BuildPlanner();
    names.forEach((name, i) => plan.addTask(name, 5, i === 0 ? [] : [names[parents[i]!]!]));
    const position = new Map(plan.order().map((name, at) => [name, at]));
    assert.equal(position.size, SIZE);
    for (let i = 1; i < SIZE; i += 7) {
      assert.ok(position.get(names[parents[i]!]!)! < position.get(names[i]!)!, `${names[i]} came too early`);
    }
    assert.equal(plan.affectedBy(names[0]!).length, SIZE - 1);
  });
});
