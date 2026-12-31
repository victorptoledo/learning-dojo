import assert from "node:assert/strict";
import { test } from "node:test";
import { firstOk, messageOf, poll } from "../mirrors.ts";

function recorder() {
  const pauses: number[] = [];
  const wait = async (ms: number) => {
    pauses.push(ms);
  };
  return { pauses, wait };
}

/** A check that gives these values, one per call. */
function answers<T>(values: T[]) {
  let calls = 0;
  const check = async () => values[calls++];
  return { check, calls: () => calls };
}

test("messageOf reads any thrown value", () => {
  assert.equal(messageOf(new TypeError("bad")), "bad");
  assert.equal(messageOf("plain text"), "plain text");
  for (const value of [42, null, undefined, { message: "not an Error" }]) {
    assert.equal(messageOf(value), "unknown error");
  }
});

test("firstOk does not call the tasks after a success", async () => {
  const called: string[] = [];
  const task = (name: string) => async () => {
    called.push(name);
    return name;
  };
  assert.equal(await firstOk([task("a"), task("b")]), "a");
  assert.deepEqual(called, ["a"]);
});

test("firstOk accepts a falsy result", async () => {
  assert.equal(await firstOk([async () => 0, async () => 1]), 0);
});

test("firstOk reports every error in order", async () => {
  const first = new Error("down");
  const tasks = [
    () => Promise.reject(first),
    () => Promise.reject("busy"),
    (): Promise<string> => {
      throw new Error("early");
    },
  ];
  await assert.rejects(firstOk(tasks), (error: unknown) => {
    assert.ok(error instanceof AggregateError);
    assert.equal(error.message, "all failed: down; busy; early");
    assert.equal(error.errors.length, 3);
    assert.equal(error.errors[0], first);
    return true;
  });
});

test("firstOk without tasks rejects", async () => {
  await assert.rejects(firstOk([]), AggregateError);
});

test("poll waits between the calls and stops at the first value", async () => {
  const { pauses, wait } = recorder();
  const { check, calls } = answers([undefined, undefined, "done", "extra"]);
  assert.equal(await poll(check, { attempts: 5, delayMs: 200, wait }), "done");
  assert.equal(calls(), 3);
  assert.deepEqual(pauses, [200, 200]);
});

test("poll accepts null and 0 as values", async () => {
  const { wait } = recorder();
  assert.equal(await poll(answers([undefined, 0]).check, { attempts: 3, delayMs: 1, wait }), 0);
  assert.equal(await poll(answers([null]).check, { attempts: 3, delayMs: 1, wait }), null);
});

test("poll gives up without a last wait", async () => {
  const { pauses, wait } = recorder();
  const { check, calls } = answers<string | undefined>([]);
  await assert.rejects(poll(check, { attempts: 3, delayMs: 50, wait }), {
    message: "not ready after 3 attempts",
  });
  assert.equal(calls(), 3);
  assert.deepEqual(pauses, [50, 50]);
});

test("an error from check rejects at once", async () => {
  const { pauses, wait } = recorder();
  const error = new Error("denied");
  await assert.rejects(
    poll(() => Promise.reject(error), { attempts: 3, delayMs: 50, wait }),
    error,
  );
  assert.deepEqual(pauses, []);
});

test("the default wait is a real pause", async () => {
  const start = performance.now();
  await poll(answers([undefined, "done"]).check, { attempts: 2, delayMs: 30 });
  assert.ok(performance.now() - start >= 25);
});
