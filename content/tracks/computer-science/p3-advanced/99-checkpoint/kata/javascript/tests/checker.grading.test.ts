import assert from "node:assert/strict";
import { test } from "node:test";
import { ProgramError, StateSpaceTooLarge, enabled, explore, finalValues, initialState, isFinal, mutualExclusion, replay, stateKey, step, validate, type Comparison, type Instr } from "../checker.ts";

const INCREMENT: Instr[] = [["load", "r", "x"], ["add", "r", 1], ["store", "x", "r"]];
const LOCKED_INCREMENT: Instr[] = [["lock", "m"], ...INCREMENT, ["unlock", "m"]];
const CAS_INCREMENT: Instr[] = [
  ["load", "old", "x"],
  ["set", "new", "old"],
  ["add", "new", 1],
  ["cas", "ok", "x", "old", "new"],
  ["jump_if", "ok", "==", 0, 0],
];
const NAIVE_LOCK: Instr[] = [
  ["load", "r", "busy"],
  ["jump_if", "r", "!=", 0, 0],
  ["store", "busy", 1],
  ["critical"],
  ["store", "busy", 0],
];

const locksInOrder = (first: string, second: string): Instr[] => [
  ["lock", first], ["lock", second], ["critical"], ["unlock", second], ["unlock", first],
];

const peterson = (me: number, other: number): Instr[] => [
  ["store", `flag${me}`, 1],
  ["store", "turn", other],
  ["load", "f", `flag${other}`],
  ["jump_if", "f", "==", 0, 6],
  ["load", "t", "turn"],
  ["jump_if", "t", "!=", me, 2],
  ["critical"],
  ["store", `flag${me}`, 0],
];

const times = <T>(count: number, item: T): T[] => new Array<T>(count).fill(item);
const additions = (count: number): Instr[] => times<Instr>(count, ["add", "r", 1]);

// ---- instructions -------------------------------------------------------------------------

test("the initial state of three threads", () => {
  const state = initialState(times(3, INCREMENT), { y: 7, x: 1 });
  assert.deepEqual(state.pcs, [0, 0, 0]);
  assert.deepEqual(state.shared, { x: 1, y: 7 });
  assert.equal(state.registers[2]!.r ?? 0, 0);
  assert.deepEqual(state.holders, {});
});

test("load, add and store", () => {
  const threads = [INCREMENT];
  const before = replay(threads, { x: 41 }, [0, 0]);
  assert.equal(before.registers[0]!.r, 42);
  assert.deepEqual(before.shared, { x: 41 });
  const after = step(threads, before, 0);
  assert.deepEqual(after.shared, { x: 42 });
  assert.ok(isFinal(threads, after));
});

test("operands are literals or registers", () => {
  const threads: Instr[][] = [[
    ["set", "a", 5], ["set", "b", "a"], ["add", "b", "a"], ["store", "x", "b"], ["store", "y", -3], ["store", "z", "never set"],
  ]];
  const state = replay(threads, { x: 0, y: 0, z: 9 }, times(6, 0));
  assert.equal(state.registers[0]!.b, 10);
  assert.deepEqual(state.shared, { x: 10, y: -3, z: 0 });
});

test("cas succeeds and fails", () => {
  const threads: Instr[][] = [[["cas", "ok", "x", 0, 9], ["cas", "again", "x", 0, 5]]];
  const first = replay(threads, { x: 0 }, [0]);
  assert.deepEqual([first.shared.x, first.registers[0]!.ok], [9, 1]);
  const second = step(threads, first, 0);
  assert.deepEqual([second.shared.x, second.registers[0]!.again], [9, 0]);
});

test("conditional jumps", () => {
  const cases: [Comparison, number, boolean][] = [
    ["==", 3, true], ["==", 4, false], ["!=", 4, true], ["!=", 3, false],
    ["<", 4, true], ["<", 3, false], [">=", 3, true], [">=", 4, false],
  ];
  for (const [comparison, value, jumps] of cases) {
    const threads: Instr[][] = [[["set", "r", 3], ["jump_if", "r", comparison, value, 3], ["critical"], ["critical"]]];
    assert.deepEqual(replay(threads, {}, [0, 0]).pcs, [jumps ? 3 : 2], `3 ${comparison} ${value}`);
  }
});

test("a jump compares with a register and can finish the thread", () => {
  const threads: Instr[][] = [[["set", "a", 2], ["set", "b", 2], ["jump_if", "a", "==", "b", 4], ["critical"]]];
  assert.ok(isFinal(threads, replay(threads, {}, [0, 0, 0])));
  const jump: Instr[][] = [[["jump", 2], ["critical"]]];
  assert.ok(isFinal(jump, replay(jump, {}, [0])));
});

test("a lock blocks other threads only while it is held", () => {
  const threads: Instr[][] = [[["lock", "m"], ["unlock", "m"]], [["lock", "m"]]];
  const held = replay(threads, {}, [0]);
  assert.deepEqual(held.holders, { m: 0 });
  assert.deepEqual(enabled(threads, held), [0]);
  const free = step(threads, held, 0);
  assert.deepEqual(free.holders, {});
  assert.deepEqual(enabled(threads, free), [1]);
});

test("unlocking a lock you do not hold is an error", () => {
  const threads: Instr[][] = [[["lock", "m"]], [["unlock", "m"]]];
  assert.throws(() => step(threads, initialState(threads, {}), 1), ProgramError);
  const held = replay(threads, {}, [0]);
  assert.throws(() => step(threads, held, 1), ProgramError);
});

test("step does not change the given state", () => {
  const threads = [INCREMENT, ...times<Instr[]>(1, [["lock", "m"], ["unlock", "m"]])];
  const states = [initialState(threads, { x: 5 })];
  const copies = [structuredClone(states[0]!)];
  for (const thread of [0, 1, 0, 0, 1]) {
    states.push(step(threads, states.at(-1)!, thread));
    copies.push(structuredClone(states.at(-1)!));
  }
  assert.deepEqual(states, copies);
});

test("finished threads are not enabled", () => {
  const threads: Instr[][] = [[["critical"]], [["critical"], ["critical"]]];
  assert.deepEqual(enabled(threads, replay(threads, {}, [0])), [1]);
  assert.deepEqual(enabled(threads, replay(threads, {}, [0, 1, 1])), []);
});

test("replay refuses a thread that cannot run", () => {
  assert.throws(() => replay([[["lock", "m"]], [["lock", "m"]]], {}, [0, 1]), RangeError);
  assert.throws(() => replay([[["critical"]]], {}, [0, 0]), RangeError);
});

// ---- validate -----------------------------------------------------------------------------

test("validate names the bad instruction", () => {
  const bad: Instr[] = [
    ["load", "r", "nope"],
    ["load", "r", "toString"],
    ["store", "nope", 1],
    ["cas", "ok", "nope", 0, 1],
    ["jump", 3],
    ["jump", -1],
    ["jump", 0.5],
    ["jump_if", "r", "==", 0, 3],
  ];
  for (const instr of bad) {
    const threads: Instr[][] = [[["critical"]], [["critical"], instr]];
    assert.throws(() => validate(threads, { x: 0 }), { name: "RangeError", message: /^thread 1, instruction 1: / }, String(instr));
    assert.throws(() => explore(threads, { x: 0 }), RangeError, String(instr));
  }
});

test("validate accepts good programs", () => {
  validate([INCREMENT, CAS_INCREMENT, NAIVE_LOCK, [["jump", 1]]], { x: 0, busy: 0 });
});

// ---- explore ------------------------------------------------------------------------------

test("lost update", () => {
  const report = explore([INCREMENT, INCREMENT], { x: 0 });
  assert.deepEqual(finalValues(report, "x"), new Set([1, 2]));
  assert.deepEqual([report.violation, report.deadlock], [null, null]);
});

test("a lock or a cas loop fixes the lost update", () => {
  for (const thread of [LOCKED_INCREMENT, CAS_INCREMENT]) {
    const report = explore(times(3, thread), { x: 0 });
    assert.deepEqual(finalValues(report, "x"), new Set([3]));
    assert.deepEqual([report.violation, report.deadlock], [null, null]);
  }
});

test("locks in opposite orders deadlock", () => {
  const threads = [locksInOrder("a", "b"), locksInOrder("b", "a")];
  const { deadlock, violation, finals } = explore(threads, {});
  assert.equal(deadlock?.length, 2);
  const stuck = replay(threads, {}, deadlock!);
  assert.deepEqual(enabled(threads, stuck), []);
  assert.ok(!isFinal(threads, stuck));
  assert.equal(violation, null);
  assert.equal(finals.length, 1);
});

test("lock ordering removes the deadlock", () => {
  const threads = [locksInOrder("a", "b"), locksInOrder("a", "b")];
  const report = explore(threads, {}, mutualExclusion(threads));
  assert.deepEqual([report.violation, report.deadlock], [null, null]);
  assert.equal(report.finals.length, 1);
});

test("a thread waiting for its own lock deadlocks", () => {
  assert.deepEqual(explore([[["lock", "m"], ["lock", "m"]]], {}).deadlock, [0]);
});

test("a naive flag lock breaks mutual exclusion", () => {
  const threads = [NAIVE_LOCK, NAIVE_LOCK];
  const { violation } = explore(threads, { busy: 0 }, mutualExclusion(threads));
  assert.equal(violation?.length, 6);
  assert.equal(mutualExclusion(threads)(replay(threads, { busy: 0 }, violation!)), false);
});

test("Peterson's algorithm keeps mutual exclusion without deadlock", () => {
  const threads = [peterson(0, 1), peterson(1, 0)];
  const report = explore(threads, { flag0: 0, flag1: 0, turn: 0 }, mutualExclusion(threads));
  assert.deepEqual([report.violation, report.deadlock], [null, null]);
  assert.deepEqual(finalValues(report, "flag0"), new Set([0]));
});

test("mutual exclusion counts the threads at a critical instruction", () => {
  const threads: Instr[][] = [[["critical"]], [["critical"]], [["store", "x", 1]]];
  const both = initialState(threads, { x: 0 });
  assert.equal(mutualExclusion(threads)(both), false);
  assert.equal(mutualExclusion(threads)(step(threads, both, 0)), true);
});

test("the reported schedule is a shortest one", () => {
  // thread 0 sets x after 20 steps; thread 1 sets it at once
  const threads: Instr[][] = [[...additions(20), ["store", "x", 1]], [["store", "x", 1]]];
  assert.deepEqual(explore(threads, { x: 0 }, (state) => state.shared.x === 0).violation, [1]);
});

test("a program error is a violation with its schedule", () => {
  const threads: Instr[][] = [[["critical"], ["critical"]], [["lock", "m"], ["critical"], ["unlock", "n"]]];
  assert.deepEqual(explore(threads, {}).violation, [1, 1, 1]);
  assert.throws(() => replay(threads, {}, [1, 1, 1]), ProgramError);
});

test("exploration goes on after a violation", () => {
  const report = explore([INCREMENT, INCREMENT], { x: 0 }, (state) => state.shared.x !== 1);
  assert.equal(report.violation?.length, 3);
  assert.deepEqual(finalValues(report, "x"), new Set([1, 2]));
});

test("the initial state can break the invariant", () => {
  assert.deepEqual(explore([INCREMENT], { x: 0 }, () => false).violation, []);
});

test("repeated states are merged", () => {
  for (const [threads, steps] of [[1, 7], [2, 5], [3, 4], [5, 3]] as const) {
    const report = explore(times(threads, additions(steps)), {});
    assert.equal(report.states, (steps + 1) ** threads);
    assert.equal(report.finals.length, 1);
  }
  // the same values, written in another order
  const swapped = explore([[["set", "a", 1]], [["store", "x", 1]], [["store", "y", 1]]], { x: 0, y: 0 });
  assert.equal(swapped.states, 8);
  assert.equal(new Set(swapped.finals.map(stateKey)).size, 1);
});

test("a deep program", () => {
  const loop: Instr[] = [["load", "i", "n"], ["add", "i", 1], ["store", "n", "i"], ["jump_if", "i", "<", 3000, 0]];
  const report = explore([loop], { n: 0 });
  assert.equal(report.states, 12_001);
  assert.deepEqual(finalValues(report, "n"), new Set([3000]));
});

test("sixteen thousand states in a few seconds", () => {
  const started = performance.now();
  assert.equal(explore(times(6, additions(4)), {}).states, 5 ** 6);
  assert.ok(performance.now() - started < 10_000, "too slow");
});

test("the limit stops a state explosion", () => {
  const started = performance.now();
  assert.throws(() => explore(times(8, additions(10)), {}, undefined, 5_000), StateSpaceTooLarge);
  assert.ok(performance.now() - started < 10_000, "too slow");
  assert.equal(explore(times(2, additions(3)), {}, undefined, 16).states, 16);
  assert.throws(() => explore(times(2, additions(3)), {}, undefined, 15), StateSpaceTooLarge);
});
