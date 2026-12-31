import assert from "node:assert/strict";
import { test } from "node:test";
import { FlightNetwork } from "../flightNetwork.ts";

function example(): FlightNetwork {
  const net = new FlightNetwork();
  net.addRoute("LIS", "MAD", 40);
  net.addRoute("MAD", "PAR", 60);
  net.addRoute("LIS", "PAR", 150);
  net.addRoute("PAR", "BER", 50);
  net.addRoute("LIS", "LON", 70);
  net.addRoute("LON", "BER", 120);
  net.addAirport("OSL");
  return net;
}

test("the example of the README", () => {
  const net = example();
  assert.equal(net.connected("BER", "LIS"), true);
  assert.equal(net.connected("LIS", "OSL"), false);
  assert.equal(net.cheapest("LIS", "BER"), 150);
  assert.equal(net.cheapest("BER", "LIS"), -1);
  assert.equal(net.cheapestWithin("LIS", "BER", 2), 190);
  assert.equal(net.cheapestWithin("LIS", "BER", 1), -1);
  assert.deepEqual(net.suggest("L", 5), ["LIS", "LON"]);
  assert.equal(net.networkCost(), -1);
});

test("the network cost once every airport is reachable", () => {
  const net = example();
  net.addRoute("OSL", "BER", 90);
  assert.equal(net.networkCost(), 40 + 60 + 50 + 70 + 90);
});

test("bad input is refused", () => {
  const net = example();
  assert.throws(() => net.addRoute("LIS", "LIS", 10), RangeError);
  assert.throws(() => net.addRoute("LIS", "MAD", -1), RangeError);
  assert.throws(() => net.addAirport("lis"), RangeError);
  assert.throws(() => net.cheapest("LIS", "NYC"), RangeError);
});
