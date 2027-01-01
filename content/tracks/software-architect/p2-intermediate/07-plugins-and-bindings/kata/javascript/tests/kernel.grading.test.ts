import assert from "node:assert/strict";
import { test } from "node:test";
import { Kernel, type KernelContext, type Plugin, serviceKey } from "../microkernel/kernel.ts";

interface Clock {
  now(): number;
}
interface Greeter {
  greet(name: string): string;
}
const CLOCK = serviceKey<Clock>("clock");
const GREETER = serviceKey<Greeter>("greeter");

/** A plugin that notes in `started` that it was started. */
function pluginsIn(started: string[]) {
  return (id: string, requires: string[] = [], body: (context: KernelContext) => void = () => {}): Plugin => ({
    id,
    requires,
    start(context) {
      started.push(id);
      body(context);
    },
  });
}

function kernelWith(...plugins: Plugin[]): Kernel {
  const kernel = new Kernel();
  for (const plugin of plugins) kernel.register(plugin);
  return kernel;
}

test("plugins start after what they require and otherwise in registration order", () => {
  const started: string[] = [];
  const plugin = pluginsIn(started);
  const states = kernelWith(
    plugin("reports", ["storage", "auth"]),
    plugin("auth", ["storage"]),
    plugin("ui"),
    plugin("storage"),
  ).start();
  assert.deepEqual(started, ["ui", "storage", "auth", "reports"]);
  assert.deepEqual([...states], started.map((id) => [id, "started"]));
});

test("plugins share services through the kernel only", () => {
  const plugin = pluginsIn([]);
  const kernel = kernelWith(
    plugin("greeter", ["clock"], (context) => {
      const now = context.lookup(CLOCK)?.now();
      context.provide(GREETER, { greet: (name) => `hello ${name} at ${now}` });
    }),
    plugin("clock", [], (context) => context.provide(CLOCK, { now: () => 42 })),
  );
  kernel.start();
  assert.equal(kernel.service(GREETER)?.greet("ana"), "hello ana at 42");
  assert.equal(kernel.service(serviceKey<Clock>("clock")), undefined, "another key with the same name");
});

test("a failing plugin is isolated and its dependents are skipped", () => {
  const started: string[] = [];
  const plugin = pluginsIn(started);
  const kernel = kernelWith(
    plugin("broken", [], (context) => {
      context.provide(CLOCK, { now: () => 1 });
      throw new Error("boom");
    }),
    plugin("needs-broken", ["broken"]),
    plugin("indirect", ["needs-broken"]),
    plugin("fine"),
  );
  assert.deepEqual(Object.fromEntries(kernel.start()), {
    broken: "failed",
    "needs-broken": "skipped",
    indirect: "skipped",
    fine: "started",
  });
  assert.deepEqual(started, ["broken", "fine"]);
  assert.equal(kernel.service(CLOCK), undefined, "services of a failed plugin are discarded");
});

test("a missing requirement skips the plugin", () => {
  const started: string[] = [];
  const plugin = pluginsIn(started);
  const states = kernelWith(plugin("export", ["pdf"]), plugin("core")).start();
  assert.deepEqual(Object.fromEntries(states), { export: "skipped", core: "started" });
  assert.deepEqual(started, ["core"]);
});

test("duplicate ids are refused", () => {
  const plugin = pluginsIn([]);
  const kernel = kernelWith(plugin("a"));
  assert.throws(() => kernel.register(plugin("a")), RangeError);
});

test("a cycle is reported before anything starts", () => {
  const started: string[] = [];
  const plugin = pluginsIn(started);
  const kernel = kernelWith(plugin("free"), plugin("x", ["y"]), plugin("y", ["x"]));
  assert.throws(() => kernel.start(), { name: "Error", message: /^(?!TODO)/ });
  assert.deepEqual(started, []);
});

test("a service can be provided only once", () => {
  const plugin = pluginsIn([]);
  const kernel = kernelWith(
    plugin("c1", [], (context) => context.provide(CLOCK, { now: () => 1 })),
    plugin("c2", [], (context) => context.provide(CLOCK, { now: () => 2 })),
  );
  assert.equal(kernel.start().get("c2"), "failed");
  assert.equal(kernel.service(CLOCK)?.now(), 1);
});
