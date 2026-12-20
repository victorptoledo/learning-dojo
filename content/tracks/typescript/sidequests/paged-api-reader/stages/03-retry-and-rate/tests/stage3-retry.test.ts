import assert from "node:assert/strict";
import { describe, test } from "node:test";
import { HttpError, paginate, rateLimited, withRetry, type FetchPage, type Page } from "../crawler.ts";
import { drain, fakeApi, pagesOf } from "./fake-api.ts";
import { fakeClock } from "./fake-clock.ts";

/** Fails with the given errors first, then answers with the page. */
function flaky<T>(errors: unknown[], page: Page<T>) {
  let calls = 0;
  const fetch: FetchPage<T> = async () => {
    const error = errors[calls++];
    if (error !== undefined) throw error;
    return page;
  };
  return { fetch, calls: () => calls };
}

describe("withRetry", () => {
  test("retries transient failures with exponential backoff", async () => {
    const clock = fakeClock();
    const api = flaky([new HttpError(503), new HttpError(500), new HttpError(429)], { items: [1] });
    const page = await withRetry(api.fetch, { attempts: 4, baseMs: 100, clock })(undefined);
    assert.deepEqual(page.items, [1]);
    assert.equal(api.calls(), 4);
    assert.deepEqual(clock.sleeps, [100, 200, 400]);
  });

  test("waits as long as Retry-After says", async () => {
    const clock = fakeClock();
    const api = flaky([new HttpError(429, 2500)], { items: [] });
    await withRetry(api.fetch, { attempts: 2, baseMs: 100, clock })(undefined);
    assert.deepEqual(clock.sleeps, [2500]);
  });

  test("gives up after the last attempt with the last error", async () => {
    const clock = fakeClock();
    const last = new HttpError(502);
    const api = flaky([new HttpError(500), last], { items: [] });
    await assert.rejects(withRetry(api.fetch, { attempts: 2, baseMs: 10, clock })(undefined), (e) => e === last);
    assert.equal(api.calls(), 2);
    assert.deepEqual(clock.sleeps, [10]);
  });

  test("does not retry errors that are not transient", async () => {
    const clock = fakeClock();
    for (const error of [new HttpError(404), new HttpError(400), new TypeError("bad json")]) {
      const api = flaky([error], { items: [] });
      await assert.rejects(withRetry(api.fetch, { attempts: 5, baseMs: 10, clock })(undefined), (e) => e === error);
      assert.equal(api.calls(), 1);
    }
    const custom = flaky([new TypeError("network")], { items: [7] });
    const retryAll = withRetry(custom.fetch, { attempts: 2, baseMs: 10, clock, retryable: () => true });
    assert.deepEqual((await retryAll(undefined)).items, [7]);
  });

  test("an abort during the wait stops at once", async () => {
    const clock = fakeClock();
    clock.hold = true;
    const controller = new AbortController();
    const api = flaky([new HttpError(503)], { items: [] });
    const pending = withRetry(api.fetch, { attempts: 3, baseMs: 1000, clock })(undefined, controller.signal);
    setTimeout(() => controller.abort(new Error("user cancelled")), 5);
    await assert.rejects(pending, /user cancelled/);
    assert.equal(api.calls(), 1);
  });

  test("bad attempts throw at once", () => {
    assert.throws(() => withRetry(flaky([], { items: [] }).fetch, { attempts: 0, baseMs: 1, clock: fakeClock() }), RangeError);
  });

  test("HttpError says its status", () => {
    const error = new HttpError(503, 10);
    assert.ok(error instanceof Error);
    assert.equal(error.name, "HttpError");
    assert.equal(error.message, "HTTP 503");
    assert.equal(error.status, 503);
    assert.equal(error.retryAfterMs, 10);
  });
});

describe("rateLimited", () => {
  test("spaces calls out to the rate after the burst", async () => {
    const clock = fakeClock(10_000);
    const api = fakeApi(pagesOf([1], [2], [3], [4], [5]));
    const starts: number[] = [];
    const timed: FetchPage<number> = (cursor, signal) => {
      starts.push(clock.now());
      return api.fetch(cursor, signal);
    };
    const { items } = await drain(paginate(rateLimited(timed, { perSecond: 4, burst: 2, clock })));
    assert.deepEqual(items, [1, 2, 3, 4, 5]);
    assert.deepEqual(starts, [10_000, 10_000, 10_250, 10_500, 10_750]);
  });

  test("tokens refill while the caller is idle, up to the burst", async () => {
    const clock = fakeClock();
    const api = fakeApi(pagesOf([1]));
    const limited = rateLimited(api.fetch, { perSecond: 2, burst: 3, clock });
    await Promise.all([limited(undefined), limited(undefined), limited(undefined)]);
    assert.deepEqual(clock.sleeps, []);
    await clock.sleep(10_000); // a long quiet time refills only up to the burst
    clock.sleeps.length = 0;
    await Promise.all([limited(undefined), limited(undefined), limited(undefined), limited(undefined)]);
    assert.deepEqual(clock.sleeps, [500]);
  });

  test("calls made at once still wait their turn", async () => {
    const clock = fakeClock();
    const api = fakeApi(pagesOf([1]));
    const limited = rateLimited(api.fetch, { perSecond: 10, clock });
    await Promise.all(Array.from({ length: 4 }, () => limited(undefined)));
    assert.deepEqual(clock.sleeps, [100, 100, 100]);
    assert.equal(api.calls.length, 4);
  });

  test("bad options throw at once", () => {
    const api = fakeApi(pagesOf([1]));
    for (const options of [{ perSecond: 0 }, { perSecond: -1 }, { perSecond: Number.POSITIVE_INFINITY }, { perSecond: 1, burst: 0 }, { perSecond: 1, burst: 1.5 }]) {
      assert.throws(() => rateLimited(api.fetch, { ...options, clock: fakeClock() }), RangeError);
    }
  });
});

describe("paginate with a signal", () => {
  test("passes the signal to each fetch and stops when it aborts", async () => {
    const controller = new AbortController();
    const signals: (AbortSignal | undefined)[] = [];
    const api = fakeApi(pagesOf([1, 2], [3], [4]));
    const fetch: FetchPage<number> = (cursor, signal) => {
      signals.push(signal);
      return api.fetch(cursor, signal);
    };
    const seen: number[] = [];
    await assert.rejects(async () => {
      for await (const item of paginate(fetch, { signal: controller.signal })) {
        seen.push(item);
        if (item === 2) controller.abort(new Error("stop now"));
      }
    }, /stop now/);
    assert.deepEqual(seen, [1, 2]);
    assert.deepEqual(api.calls, ["first"]);
    assert.equal(signals[0], controller.signal);
  });
});
