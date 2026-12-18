import assert from "node:assert/strict";
import { get, type IncomingMessage } from "node:http";
import type { AddressInfo } from "node:net";
import { test } from "node:test";
import { createSseServer, EventHub, formatEvent } from "../live.ts";

test("events are framed for the wire", () => {
  assert.equal(formatEvent({ data: "hello" }), "data: hello\n\n");
  assert.equal(formatEvent({ id: "7", event: "order", data: '{"a":1}', retry: 5000 }), 'id: 7\nevent: order\nretry: 5000\ndata: {"a":1}\n\n');
  assert.equal(formatEvent({ data: "one\ntwo\r\nthree" }), "data: one\ndata: two\ndata: three\n\n");
  assert.equal(formatEvent({ data: "" }), "data: \n\n");
  assert.throws(() => formatEvent({ id: "1\n2", data: "x" }));
  assert.throws(() => formatEvent({ event: "a\rb", data: "x" }));
});

test("the hub numbers events and replays a bounded history", () => {
  const hub = new EventHub(3);
  assert.deepEqual(hub.since(0), []);
  for (let i = 1; i <= 5; i++) hub.publish("tick", { n: i });
  assert.deepEqual(hub.since(5), []);
  assert.deepEqual(hub.since(3)?.map((e) => e.id), [4, 5]);
  assert.deepEqual(hub.since(2)?.map((e) => e.id), [3, 4, 5]);
  assert.equal(hub.since(1), null);
  assert.equal(hub.since(0), null);
  const seen: number[] = [];
  const stop = hub.subscribe((e) => seen.push(e.id));
  assert.equal(hub.subscribers, 1);
  hub.publish("tick", { n: 6 });
  stop();
  hub.publish("tick", { n: 7 });
  assert.deepEqual(seen, [6]);
  assert.equal(hub.subscribers, 0);
  assert.equal(hub.publish("order", { id: "a" }).data, '{"id":"a"}');
});

async function withServer(hub: EventHub, heartbeatMs: number, body: (port: number) => Promise<void>): Promise<void> {
  const server = createSseServer(hub, { heartbeatMs, retryMs: 3000 });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  try {
    await body((server.address() as AddressInfo).port);
  } finally {
    server.closeAllConnections();
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}

function open(port: number, headers: Record<string, string> = {}): Promise<{ res: IncomingMessage; read: (until: string) => Promise<string> }> {
  return new Promise((resolve, reject) => {
    get({ host: "127.0.0.1", port, path: "/events", headers }, (res) => {
      let text = "";
      const waiters: (() => void)[] = [];
      res.setEncoding("utf8");
      res.on("data", (chunk: string) => {
        text += chunk;
        waiters.splice(0).forEach((w) => w());
      });
      const read = (until: string) =>
        new Promise<string>((done, fail) => {
          const timer = setTimeout(() => fail(new Error(`timed out waiting for ${JSON.stringify(until)}; got ${JSON.stringify(text)}`)), 2_000);
          const check = () => {
            if (text.includes(until)) {
              clearTimeout(timer);
              done(text);
            } else waiters.push(check);
          };
          check();
        });
      resolve({ res, read });
    }).on("error", reject);
  });
}

test("a client gets the stream headers, the retry hint and live events", async () => {
  const hub = new EventHub(10);
  await withServer(hub, 60_000, async (port) => {
    const { res, read } = await open(port);
    assert.equal(res.statusCode, 200);
    assert.equal(res.headers["content-type"], "text/event-stream; charset=utf-8");
    assert.equal(res.headers["cache-control"], "no-cache");
    assert.equal(res.headers["x-accel-buffering"], "no");
    await read("retry: 3000\n\n");
    hub.publish("order", { id: 1 });
    const text = await read('data: {"id":1}\n\n');
    assert.equal(text, 'retry: 3000\n\nid: 1\nevent: order\ndata: {"id":1}\n\n');
    res.destroy();
  });
});

test("a reconnecting client resumes after its last event", async () => {
  const hub = new EventHub(3);
  for (let i = 1; i <= 4; i++) hub.publish("tick", i);
  await withServer(hub, 60_000, async (port) => {
    const resumed = await open(port, { "Last-Event-ID": "2" });
    const text = await resumed.read("id: 4\n");
    assert.match(text, /^retry: 3000\n\nid: 3\nevent: tick\ndata: 3\n\nid: 4\n/);
    resumed.res.destroy();
    const lost = await open(port, { "Last-Event-ID": "0" });
    assert.equal(await lost.read("data: {}\n\n"), "retry: 3000\n\nevent: reset\ndata: {}\n\n");
    lost.res.destroy();
  });
});

test("heartbeats keep the connection open and closed clients are dropped", async () => {
  const hub = new EventHub(3);
  await withServer(hub, 30, async (port) => {
    const client = await open(port);
    const text = await client.read(": ping\n\n: ping\n\n");
    assert.ok(text.startsWith("retry: 3000\n\n: ping\n\n"));
    assert.equal(hub.subscribers, 1);
    client.res.destroy();
    for (let i = 0; i < 50 && hub.subscribers > 0; i++) await new Promise((r) => setTimeout(r, 10));
    assert.equal(hub.subscribers, 0);
  });
});

test("other paths and methods", async () => {
  await withServer(new EventHub(1), 60_000, async (port) => {
    const status = await new Promise<number | undefined>((resolve) => get({ host: "127.0.0.1", port, path: "/nope" }, (res) => { res.resume(); resolve(res.statusCode); }));
    assert.equal(status, 404);
  });
});
