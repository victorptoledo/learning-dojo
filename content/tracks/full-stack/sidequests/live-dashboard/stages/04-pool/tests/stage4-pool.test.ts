import assert from "node:assert/strict";
import { test } from "node:test";
import { type Connection, ConnectionError, Pool, PoolTimeout, poolSize } from "../live.ts";

function factory() {
  const closed: number[] = [];
  let next = 1;
  const open = async (): Promise<Connection> => {
    const id = next++;
    return { id, query: async (sql: string) => `${id}: ${sql}`, close: () => closed.push(id) };
  };
  return { open, closed };
}

function clock(start = 0) {
  let t = start;
  return { now: () => t, advance: (ms: number) => (t += ms) };
}

test("connections are reused before new ones are opened", async () => {
  const f = factory();
  const pool = new Pool(f.open, { max: 2, acquireTimeoutMs: 100, idleMs: 1000 }, clock().now);
  const a = await pool.acquire();
  pool.release(a);
  const b = await pool.acquire();
  assert.equal(b.id, a.id);
  const c = await pool.acquire();
  assert.equal(c.id, 2);
  assert.equal(pool.opened, 2);
  assert.deepEqual(pool.stats(), { open: 2, idle: 0, waiting: 0 });
});

test("when all are busy, callers wait in order", async () => {
  const f = factory();
  const pool = new Pool(f.open, { max: 1, acquireTimeoutMs: 500, idleMs: 1000 }, clock().now);
  const first = await pool.acquire();
  const order: number[] = [];
  const second = pool.acquire().then((c) => {
    order.push(2);
    return c;
  });
  const third = pool.acquire().then((c) => {
    order.push(3);
    return c;
  });
  assert.equal(pool.stats().waiting, 2);
  pool.release(first);
  const s = await second;
  pool.release(s);
  await third;
  assert.deepEqual(order, [2, 3]);
  assert.equal(pool.opened, 1);
});

test("a caller that waits too long gets a timeout", async () => {
  const f = factory();
  const pool = new Pool(f.open, { max: 1, acquireTimeoutMs: 50, idleMs: 1000 }, clock().now);
  await pool.acquire();
  const start = Date.now();
  await assert.rejects(pool.acquire(), (e: unknown) => e instanceof PoolTimeout && /within 50 ms/.test(e.message));
  assert.ok(Date.now() - start >= 40);
  assert.equal(pool.stats().waiting, 0);
});

test("use releases the connection, and drops it when it broke", async () => {
  const f = factory();
  const pool = new Pool(f.open, { max: 2, acquireTimeoutMs: 100, idleMs: 1000 }, clock().now);
  assert.equal(await pool.use((c) => c.query("SELECT 1")), "1: SELECT 1");
  assert.deepEqual(pool.stats(), { open: 1, idle: 1, waiting: 0 });
  await assert.rejects(pool.use(async () => {
    throw new Error("constraint violated");
  }), /constraint/);
  assert.deepEqual(pool.stats(), { open: 1, idle: 1, waiting: 0 });
  await assert.rejects(pool.use(async () => {
    throw new ConnectionError("socket closed");
  }), /socket closed/);
  assert.deepEqual(f.closed, [1]);
  assert.deepEqual(pool.stats(), { open: 0, idle: 0, waiting: 0 });
});

test("a broken connection makes room for a waiting caller", async () => {
  const f = factory();
  const pool = new Pool(f.open, { max: 1, acquireTimeoutMs: 500, idleMs: 1000 }, clock().now);
  const first = await pool.acquire();
  const waiting = pool.acquire();
  pool.release(first, true);
  const fresh = await waiting;
  assert.equal(fresh.id, 2);
  assert.deepEqual(pool.stats(), { open: 1, idle: 0, waiting: 0 });
});

test("a failed open does not leak a slot", async () => {
  let fail = true;
  const pool = new Pool(async () => {
    if (fail) throw new Error("database is starting");
    return { id: 9, query: async () => null, close: () => {} };
  }, { max: 1, acquireTimeoutMs: 50, idleMs: 1000 }, clock().now);
  await assert.rejects(pool.acquire(), /starting/);
  fail = false;
  assert.equal((await pool.acquire()).id, 9);
});

test("idle connections are closed after a while", async () => {
  const f = factory();
  const c = clock();
  const pool = new Pool(f.open, { max: 3, acquireTimeoutMs: 100, idleMs: 1000 }, c.now);
  const [a, b] = [await pool.acquire(), await pool.acquire()];
  pool.release(a);
  c.advance(600);
  pool.release(b);
  c.advance(500);
  assert.equal(pool.evictIdle(), 1);
  assert.deepEqual(f.closed, [1]);
  assert.deepEqual(pool.stats(), { open: 1, idle: 1, waiting: 0 });
  assert.throws(() => new Pool(f.open, { max: 0, acquireTimeoutMs: 1, idleMs: 1 }, c.now), RangeError);
});

test("pool size per instance", () => {
  assert.equal(poolSize(100, 10, 9), 10);
  assert.equal(poolSize(100, 10, 4), 22);
  assert.throws(() => poolSize(100, 10, 200), /200 instances cannot share 90 connections/);
});
