import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import type { RateProvider } from "../rateProvider.ts";
import { Database } from "../database.ts";
import type { EntryView } from "../models.ts";
import { FakeRates } from "../rateProvider.ts";
import { build } from "../wiring.ts";
import { serve } from "./client.ts";
import { FakeClock } from "./clock.ts";

const NEWEST_FIRST = ["Rent", "Saved 100% of it", "Coffee", "Refund O'Brien Ltd", "Salary"];
const MINUTE = 60_000;

/** One instance of the API, with a fake rates service, clock and sleep, and two accounts. */
async function start(t: TestContext, database = new Database(), provider?: RateProvider) {
  const rates = new FakeRates();
  const clock = new FakeClock();
  const waits: number[] = [];
  const send = await serve(
    t,
    build(database, provider ?? rates, clock.now, async (ms) => {
      waits.push(ms);
    }),
  );
  /** A GET that must answer with this status. */
  const get = async (path: string, status = 200, user = "ada") => {
    const answer = await send("GET", path, undefined, user === "" ? {} : { "X-User": user });
    assert.equal(answer.status, status, `GET ${path}: ${answer.text}`);
    return answer;
  };
  return { database, rates, clock, waits, send, get };
}

function seed(database: Database) {
  const ada = database.addAccount("ada", "Main", "USD", 12345, 50000);
  const bob = database.addAccount("bob", "Savings", "USD", 777);
  database.addEntry(ada, "2026-11-01", "Salary", 300000);
  database.addEntry(ada, "2026-11-02", "Refund O'Brien Ltd", 2500);
  database.addEntry(ada, "2026-11-03", "Coffee", -450);
  database.addEntry(ada, "2026-11-04", "Saved 100% of it", -1000);
  database.addEntry(ada, "2026-11-05", "Rent", -120000);
  database.addEntry(bob, "2026-11-02", "Bob secret bonus", 999999);
  return { ada: `/accounts/${ada}`, bob: `/accounts/${bob}`, adaId: ada, bobId: bob };
}

// API security

test("the owner sees the account but not the internal fields", async (t) => {
  const { database, get } = await start(t);
  const { ada, adaId } = seed(database);
  const view = { id: adaId, nickname: "Main", currency: "USD", balanceCents: 12345 };
  assert.deepEqual((await get(ada)).json, view);
});

test("another user's account answers like a missing one on every endpoint", async (t) => {
  const { database, rates, get, send } = await start(t);
  const { bob, bobId } = seed(database);
  const missing = (await get("/accounts/999999", 404)).json;
  for (const path of ["", "/entries", "/balance?in=EUR"]) {
    assert.deepEqual((await get(bob + path, 404)).json, missing, path);
  }
  const renamed = await send("PATCH", bob, { nickname: "mine now" }, { "X-User": "ada" });
  assert.equal(renamed.status, 404);
  assert.equal(database.findAccount(bobId)?.nickname, "Savings");
  assert.equal(rates.calls, 0, "no rate is fetched for an account the caller cannot see");
});

test("a request without a user is a 401", async (t) => {
  const { database, get } = await start(t);
  await get(seed(database).ada, 401, "");
});

test("a PATCH changes the nickname and nothing else", async (t) => {
  const { database, send } = await start(t);
  const { ada, adaId } = seed(database);
  const before = database.findAccount(adaId);
  const body = {
    nickname: "Holiday",
    owner: "mallory",
    balanceCents: 99999999,
    overdraftLimitCents: 1000000,
    currency: "EUR",
  };
  const { status, json } = await send("PATCH", ada, body, { "X-User": "ada" });
  assert.equal(status, 200);
  assert.deepEqual([json.nickname, json.balanceCents], ["Holiday", 12345]);
  assert.deepEqual({ ...database.findAccount(adaId) }, { ...before, nickname: "Holiday" });
});

test("a blank or too long nickname is a 400", async (t) => {
  const { database, send } = await start(t);
  const { ada, adaId } = seed(database);
  for (const nickname of ["", "  ", "x".repeat(41), null]) {
    assert.equal((await send("PATCH", ada, { nickname }, { "X-User": "ada" })).status, 400, `${nickname}`);
  }
  assert.equal(database.findAccount(adaId)?.nickname, "Main");
});

test("entries: the order, the size and the search", async (t) => {
  const { database, get } = await start(t);
  const { ada } = seed(database);
  const cases: [Record<string, string>, string[]][] = [
    [{}, NEWEST_FIRST],
    [{ size: "2" }, ["Rent", "Saved 100% of it"]],
    [{ sort: "bookedOn", size: "2" }, ["Salary", "Refund O'Brien Ltd"]],
    [{ sort: "amount", size: "3" }, ["Rent", "Saved 100% of it", "Coffee"]],
    [{ sort: "-amount", size: "3" }, ["Salary", "Refund O'Brien Ltd", "Coffee"]],
    [{ size: "100" }, NEWEST_FIRST],
    [{ q: "o'brien" }, ["Refund O'Brien Ltd"]],
    [{ q: "COFF" }, ["Coffee"]],
  ];
  for (const [query, expected] of cases) {
    const { json } = await get(`${ada}/entries?${new URLSearchParams(query)}`);
    assert.deepEqual(json.map((entry: EntryView) => entry.description), expected, JSON.stringify(query));
  }
  const [coffee] = (await get(`${ada}/entries?q=coffee`)).json;
  assert.deepEqual([coffee.bookedOn, coffee.amount], ["2026-11-03", -450]);
});

test("the search text is data, not SQL and not a pattern", async (t) => {
  const { database, get } = await start(t);
  const { ada } = seed(database);
  const search = async (q: string) => {
    const { json } = await get(`${ada}/entries?${new URLSearchParams({ q })}`);
    return json.map((entry: EntryView) => entry.description);
  };
  assert.deepEqual(await search("' or account_id <> 0 or description like '"), []);
  assert.deepEqual(await search("100%"), ["Saved 100% of it"], "% is a character, not a wildcard");
  assert.deepEqual(await search("_"), [], "_ is a character, not a wildcard");
});

test("a size outside the limits is a 400", async (t) => {
  const { database, get } = await start(t);
  const { ada } = seed(database);
  for (const size of ["0", "101", "-1", "all", "1.5"]) await get(`${ada}/entries?size=${size}`, 400);
});

test("a sort outside the allow-list is a 400", async (t) => {
  const { database, get } = await start(t);
  const { ada } = seed(database);
  const subquery = "case when (select count(*) from accounts where owner = 'bob') > 0 then amount else id end";
  for (const sort of ["description", "id", "constructor", subquery]) {
    await get(`${ada}/entries?${new URLSearchParams({ sort })}`, 400);
  }
});

// Resilience

test("the same currency needs no rate", async (t) => {
  const { database, rates, get } = await start(t);
  const { json } = await get(`${seed(database).ada}/balance?in=USD`);
  assert.deepEqual(json, { currency: "USD", amountCents: 12345, stale: false });
  assert.equal(rates.calls, 0);
});

test("timeouts are retried with backoff", async (t) => {
  const { database, rates, waits, get } = await start(t);
  rates.failuresLeft = 2;
  const { json } = await get(`${seed(database).ada}/balance?in=EUR`);
  assert.deepEqual(json, { currency: "EUR", amountCents: 11280, stale: false });
  assert.equal(rates.calls, 3);
  assert.deepEqual(waits, [100, 200]);
});

test("an unknown currency is a 400 and not retried", async (t) => {
  const { database, rates, waits, get } = await start(t);
  await get(`${seed(database).ada}/balance?in=XYZ`, 400);
  assert.equal(rates.calls, 1);
  assert.deepEqual(waits, []);
});

test("without a known rate, an outage is a 503 with Retry-After", async (t) => {
  const { database, rates, get } = await start(t);
  rates.down = true;
  const { headers } = await get(`${seed(database).ada}/balance?in=EUR`, 503);
  assert.equal(headers.get("Retry-After"), "30");
  assert.equal(rates.calls, 3);
});

test("during an outage, every instance serves the last known rate", async (t) => {
  const { database, get } = await start(t);
  const { ada } = seed(database);
  await get(`${ada}/balance?in=EUR`);
  const another = await start(t, database);
  another.rates.down = true;
  const { json } = await another.get(`${ada}/balance?in=EUR`);
  assert.deepEqual(json, { currency: "EUR", amountCents: 11280, stale: true });
});

test("the breaker opens, stops calls and closes after a good trial", async (t) => {
  const { database, rates, clock, waits, get } = await start(t);
  const path = `${seed(database).ada}/balance?in=EUR`;
  rates.down = true;
  await get(path, 503);
  await get(path, 503);
  assert.equal(rates.calls, 5, "the fifth failure opens the circuit");

  const before = waits.length;
  await get(path, 503);
  assert.equal(rates.calls, 5, "an open circuit fails fast");
  assert.equal(waits.length, before, "an open circuit is not retried");

  rates.down = false;
  clock.advance(30_000);
  assert.equal((await get(path)).json.stale, false);
  assert.equal(rates.calls, 6);
});

// SRE

const near = (actual: number, expected: number) =>
  assert.ok(Math.abs(actual - expected) < 1e-6, `${actual} is not ${expected}`);

test("server failures burn the budget, and client mistakes do not", async (t) => {
  const { database, rates, get } = await start(t);
  const { ada, bob } = seed(database);
  await get("/slo");
  await get(ada);
  await get(`${ada}/entries`);
  await get(bob, 404);
  await get(`${ada}/entries?sort=id`, 400);
  await get(ada, 401, "");
  rates.down = true;
  await get(`${ada}/balance?in=EUR`, 503);

  const { json } = await get("/slo");
  assert.deepEqual([json.total, json.good, json.paging], [6, 5, true]);
  near(json.availability, 5 / 6);
  near(json.burnRate, 1 / 6 / 0.01);
  near(json.budgetRemaining, 1 - 1 / 6 / 0.01);
});

test("an unexpected error is a bad request", async (t) => {
  const { database, get } = await start(t, new Database(), {
    rate: () => Promise.reject(new TypeError("a bug")),
  });
  await get(`${seed(database).ada}/balance?in=EUR`, 500);
  const { json } = await get("/slo");
  assert.deepEqual([json.total, json.good], [1, 0]);
});

test("the window slides, and a slow burn does not page", async (t) => {
  const { database, rates, clock, get } = await start(t);
  const { ada } = seed(database);
  for (let i = 0; i < 9; i++) await get(ada);
  rates.down = true;
  await get(`${ada}/balance?in=EUR`, 503);
  const { json } = await get("/slo");
  assert.equal(json.total, 10);
  near(json.burnRate, 10);
  assert.equal(json.paging, false, "a burn rate of 10 is below the page threshold");

  clock.advance(30 * MINUTE);
  await get(ada);
  clock.advance(30 * MINUTE);
  assert.equal((await get("/slo")).json.total, 1, "a request from an hour ago is out");
  clock.advance(30 * MINUTE);
  const empty = { total: 0, good: 0, availability: 1, burnRate: 0, budgetRemaining: 1, paging: false };
  assert.deepEqual((await get("/slo")).json, empty);
});
