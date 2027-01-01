import assert from "node:assert/strict";
import { test } from "node:test";
import { FlightNetwork } from "../flightNetwork.ts";
import { within } from "./limit.ts";
import { seeded } from "./random.ts";

const LIMIT = 6_000;

type Random = (n: number) => number;
type Route = readonly [from: string, to: string, price: number];

/** A code of this length for an index: 0 → AAAAA, 1 → AAAAB, ... */
function code(index: number, length: number): string {
  let letters = "";
  for (let i = 0; i < length; i++) {
    letters = String.fromCharCode(65 + (index % 26)) + letters;
    index = Math.floor(index / 26);
  }
  return letters;
}

const codes = (size: number, length: number, step = 1) => Array.from({ length: size }, (_, i) => code(step * i, length));

const pick = <T>(random: Random, items: T[]): T => items[random(items.length)]!;

function network(routes: Iterable<Route>): FlightNetwork {
  const net = new FlightNetwork();
  for (const [from, to, price] of routes) net.addRoute(from, to, price);
  return net;
}

// ---- slow references on small networks ----

function slowConnected(routes: Route[], a: string, b: string): boolean {
  const region = new Set([a]);
  for (let round = 0; round < routes.length; round++) {
    for (const [from, to] of routes) if (region.has(from) || region.has(to)) region.add(from).add(to);
  }
  return region.has(b);
}

/** The cheapest walk, by trying every walk. */
function slowWithin(routes: Route[], at: string, target: string, flights: number): number {
  const here = at === target ? 0 : Infinity;
  if (flights === 0) return here;
  const rest = routes.filter(([from]) => from === at)
    .map(([, to, price]) => price + slowWithin(routes, to, target, flights - 1));
  return Math.min(here, ...rest);
}

/** Prim's algorithm, looking at every route in every step. */
function slowNetwork(names: string[], routes: Route[]): number {
  const joined = new Set([names[0]!]);
  let total = 0;
  while (joined.size < names.length) {
    let best: Route | undefined;
    for (const route of routes) {
      if (joined.has(route[0]) !== joined.has(route[1]) && (!best || route[2] < best[2])) best = route;
    }
    if (!best) return -1;
    joined.add(best[0]).add(best[1]);
    total += best[2];
  }
  return total;
}

const orMinusOne = (price: number) => (price === Infinity ? -1 : price);

test("every answer matches slow references on random networks", () => {
  const random = seeded(31);
  for (let round = 0; round < 300; round++) {
    const size = 2 + random(5);
    const names = [...new Set(Array.from({ length: size }, () => code(random(27), 1 + random(3))))];
    const net = new FlightNetwork();
    const routes: Route[] = [];
    names.forEach((name) => net.addAirport(name));
    for (let i = random(2 * size); i > 0; i--) {
      const [a, b, x, y] = [pick(random, names), pick(random, names), pick(random, names), pick(random, names)];
      if (a === b) continue;
      const price = random(4) === 0 ? 0 : random(30);
      net.addRoute(a, b, price);
      routes.push([a, b, price]);
      assert.equal(net.connected(x, y), slowConnected(routes, x, y), `connected ${x} ${y} after ${routes.join(" ")}`);
    }
    const context = `${names} with ${routes.join(" ")}`;
    for (let i = 0; i < 6; i++) {
      const [a, b, flights] = [pick(random, names), pick(random, names), random(4)];
      assert.equal(net.cheapest(a, b), orMinusOne(slowWithin(routes, a, b, names.length - 1)), `${a} → ${b}, ${context}`);
      const expected = orMinusOne(slowWithin(routes, a, b, flights));
      assert.equal(net.cheapestWithin(a, b, flights), expected, `${a} → ${b} within ${flights}, ${context}`);
    }
    assert.equal(net.networkCost(), slowNetwork(names, routes), context);
    const degree = (name: string) => routes.filter(([from, to]) => from === name || to === name).length;
    for (const prefix of ["", names[0]![0]!, names[0]!]) {
      const limit = random(4);
      const hits = names.filter((name) => name.startsWith(prefix)).sort().sort((a, b) => degree(b) - degree(a));
      assert.deepEqual(net.suggest(prefix, limit), hits.slice(0, limit), `suggest "${prefix}" ${limit}, ${context}`);
    }
  }
});

test("the flight limit counts flights, not the cheapest path found first", () => {
  const net = network([["A", "B", 1], ["B", "C", 1], ["C", "D", 1], ["A", "C", 5]]);
  // The cheapest way to C has two flights; within two flights to D, C must be reached in one.
  assert.equal(net.cheapest("A", "D"), 3);
  assert.deepEqual([1, 2, 3].map((limit) => net.cheapestWithin("A", "D", limit)), [-1, 6, 3]);
  assert.equal(net.cheapestWithin("A", "A", 0), 0);
  assert.equal(net.cheapestWithin("A", "B", 0), -1);
});

test("one round adds at most one flight, whatever the order of the routes", () => {
  const net = network([["A", "B", 1], ["B", "C", 1], ["C", "D", 1], ["D", "E", 1], ["A", "E", 100]]);
  const limits = [1, 2, 3, 4, Number.MAX_SAFE_INTEGER];
  assert.deepEqual(limits.map((limit) => net.cheapestWithin("A", "E", limit)), [100, 100, 100, 4, 4]);
});

test("parallel routes, zero prices and one-way routes", () => {
  const net = network([["A", "B", 9], ["A", "B", 4], ["B", "C", 0], ["C", "A", 0]]);
  assert.equal(net.cheapest("A", "C"), 4);
  assert.equal(net.cheapest("B", "A"), 0);
  assert.equal(net.cheapest("C", "C"), 0);
  assert.equal(net.networkCost(), 0);
  assert.deepEqual(net.suggest("", 10), ["A", "B", "C"]);
  assert.deepEqual(net.suggest("Z", 3), []);
  assert.deepEqual(net.suggest("A", 0), []);
});

test("networks of one airport or none", () => {
  const net = new FlightNetwork();
  assert.equal(net.networkCost(), 0);
  net.addAirport("SOLO");
  net.addAirport("SOLO");
  assert.equal(net.networkCost(), 0);
  assert.equal(net.connected("SOLO", "SOLO"), true);
  assert.equal(net.cheapest("SOLO", "SOLO"), 0);
  assert.deepEqual(net.suggest("SO", 2), ["SOLO"]);
  net.addAirport("DUO");
  assert.equal(net.networkCost(), -1);
  assert.equal(net.connected("SOLO", "DUO"), false);
});

test("bad input is refused", () => {
  const net = network([["LIS", "MAD", 1]]);
  for (const bad of ["", "lis", "L1S", "ABCDEFGHI", "LÍS", " LIS", "LIS\n"]) {
    assert.throws(() => net.addAirport(bad), RangeError, `"${bad}"`);
    assert.throws(() => net.addRoute(bad, "LIS", 1), RangeError, `"${bad}"`);
  }
  assert.throws(() => net.connected("LIS", "OPO"), RangeError);
  assert.throws(() => net.cheapest("OPO", "LIS"), RangeError);
  assert.throws(() => net.cheapestWithin("LIS", "OPO", 2), RangeError);
  assert.throws(() => net.cheapestWithin("LIS", "MAD", -1), RangeError);
  assert.throws(() => net.suggest("l", 3), RangeError);
  assert.throws(() => net.suggest("L", -1), RangeError);
  // a refused route leaves nothing behind
  assert.throws(() => net.addRoute("OPO", "OPO", 1), RangeError);
  assert.throws(() => net.addRoute("OPO", "FAO", -1), RangeError);
  assert.throws(() => net.addRoute("OPO", "fao", 1), RangeError);
  assert.throws(() => net.cheapest("OPO", "LIS"), RangeError);
  assert.equal(net.networkCost(), 1);
});

// ---- scale ----

test("regions answer while routes arrive", () => {
  const size = 200_000;
  const random = seeded(7);
  const names = codes(size, 4);
  within(LIMIT, () => {
    const net = new FlightNetwork();
    names.forEach((name) => net.addAirport(name));
    for (let i = 0; i < size; i++) {
      // a long chain first (deep trees without union by size), then random routes
      const [a, b] = i < size / 2 ? [names[i]!, names[i + 1]!] : [pick(random, names), pick(random, names)];
      if (a !== b) net.addRoute(a, b, 1);
      net.connected(pick(random, names), pick(random, names));
    }
    assert.equal(net.connected(names[0]!, names[size / 2]!), true);
  });
});

function* bigRoutes(random: Random, names: string[], extra: number): Generator<Route> {
  for (let i = 1; i < names.length; i++) yield [names[i - 1]!, names[i]!, 1_000]; // everything is reachable
  for (let i = 0; i < extra; i++) {
    const [a, b] = [pick(random, names), pick(random, names)];
    if (a !== b) yield [a, b, 1 + random(500)];
  }
}

test("cheapest fares and flight limits on a large network", () => {
  const random = seeded(11);
  const names = codes(50_000, 5);
  const net = within(LIMIT, () => network(bigRoutes(random, names, 300_000)));
  within(LIMIT, () => {
    for (let i = 0; i < 8; i++) {
      const [a, b] = [pick(random, names), pick(random, names)];
      const [best, few, more] = [net.cheapest(a, b), net.cheapestWithin(a, b, 3), net.cheapestWithin(a, b, 8)];
      assert.ok(best >= 0 && (more === -1 || best <= more), `${a} → ${b}: ${best} but ${more} within 8`);
      assert.ok(few === -1 || (more !== -1 && more <= few), `${a} → ${b}: ${few} within 3 but ${more} within 8`);
    }
  });
});

test("a huge flight limit on a long chain", () => {
  const names = codes(60_000, 4);
  within(LIMIT, () => {
    const net = network(names.slice(1).map((name, i): Route => [names[i]!, name, 2]));
    const limits = [Number.MAX_SAFE_INTEGER, 59_999, 59_998, 50];
    const prices = limits.map((limit) => net.cheapestWithin(names[0]!, names.at(-1)!, limit));
    assert.deepEqual(prices, [119_998, 119_998, -1, -1]);
  });
});

test("the network cost of a large network", () => {
  const names = codes(60_000, 5);
  within(LIMIT, () => {
    const net = network(bigRoutes(seeded(31), names, 300_000));
    const first = net.networkCost();
    assert.ok(first > 0);
    net.addRoute(names[0]!, names.at(-1)!, 0);
    assert.ok(net.networkCost() <= first);
  });
});

test("the network cost matches Prim on a medium network", () => {
  const names = codes(500, 5);
  const routes = [...bigRoutes(seeded(41), names, 2_000)];
  assert.equal(network(routes).networkCost(), slowNetwork(names, routes));
});

test("suggestions only look below the prefix", () => {
  const random = seeded(51);
  const names = codes(140_000, 5, 3);
  within(LIMIT, () => {
    const net = new FlightNetwork();
    names.forEach((name) => net.addAirport(name));
    for (const [a, b] of bigRoutes(random, names.slice(0, 60_000), 0)) net.addRoute(b, a, 1);
    for (let i = 0; i < 30_000; i++) {
      const prefix = pick(random, names).slice(0, 3);
      const found = net.suggest(prefix, 5);
      if (found.length === 0 || !found.every((name) => name.startsWith(prefix))) assert.fail(`${prefix}: ${found}`);
    }
  });
});
