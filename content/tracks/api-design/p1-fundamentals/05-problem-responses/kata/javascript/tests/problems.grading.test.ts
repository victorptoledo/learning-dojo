import type { TestContext } from "node:test";
import assert from "node:assert/strict";
import { test } from "node:test";
import { createApi } from "../api.ts";
import { Bank } from "../bank.ts";
import { type Answer, serve } from "./client.ts";

const TYPE = "https://api.dojo.example/problems/";

async function start(t: TestContext) {
  t.mock.method(console, "error", () => {});
  const send = await serve(t, createApi(new Bank()));
  const withdraw = (account: string, body: unknown) => send("POST", `/accounts/${account}/withdrawals`, body);
  return { send, withdraw };
}

/** The members of a problem detail, after checking what every problem has. */
function problem(answer: Answer, status: number) {
  assert.equal(answer.status, status, answer.text);
  assert.match(answer.headers.get("Content-Type") ?? "", /^application\/problem\+json/);
  assert.equal(answer.json.status, status);
  assert.ok(!("error" in answer.json));
  return answer.json;
}

test("a withdrawal is 201 Created with its Location", async (t) => {
  const { withdraw } = await start(t);
  const answer = await withdraw("acc-1", { amountCents: 1500, reference: "groceries" });
  assert.equal(answer.status, 201);
  assert.match(answer.headers.get("Location") ?? "", /\/accounts\/acc-1\/withdrawals\/1$/);
  assert.deepEqual(answer.json, {
    id: 1,
    accountId: "acc-1",
    amountCents: 1500,
    reference: "groceries",
    balanceAfterCents: 8500,
  });
});

test("an unknown account is a 404 problem with every member", async (t) => {
  const { send } = await start(t);
  assert.deepEqual(problem(await send("GET", "/accounts/acc-9"), 404), {
    type: TYPE + "account-not-found",
    title: "Account not found",
    status: 404,
    detail: "account acc-9 does not exist",
    instance: "/accounts/acc-9",
  });
});

test("withdrawing from an unknown account is 404 too", async (t) => {
  const { withdraw } = await start(t);
  const body = problem(await withdraw("acc-9", { amountCents: 100, reference: "rent" }), 404);
  assert.equal(body.type, TYPE + "account-not-found");
  assert.equal(body.instance, "/accounts/acc-9/withdrawals");
});

test("a frozen account is a 409 Conflict problem", async (t) => {
  const { withdraw } = await start(t);
  const body = problem(await withdraw("acc-3", { amountCents: 100, reference: "rent" }), 409);
  assert.equal(body.type, TYPE + "account-frozen");
  assert.equal(body.title, "Account frozen");
  assert.equal(body.detail, "account acc-3 is frozen");
});

test("insufficient funds is a 422 problem with extension members", async (t) => {
  const { send, withdraw } = await start(t);
  assert.deepEqual(problem(await withdraw("acc-2", { amountCents: 900, reference: "bike" }), 422), {
    type: TYPE + "insufficient-funds",
    title: "Insufficient funds",
    status: 422,
    detail: "balance 500 is less than the 900 requested",
    instance: "/accounts/acc-2/withdrawals",
    balance: 500,
    requested: 900,
  });
  assert.equal((await send("GET", "/accounts/acc-2")).json.balanceCents, 500);
});

test("invalid fields are a 400 problem with one JSON pointer per error", async (t) => {
  const { withdraw } = await start(t);
  const body = problem(await withdraw("acc-1", { amountCents: -5, reference: "" }), 400);
  assert.equal(body.type, TYPE + "validation-error");
  assert.equal(body.title, "Invalid request");
  assert.equal(body.detail, "the request has 2 invalid fields");
  assert.equal(body.instance, "/accounts/acc-1/withdrawals");
  assert.deepEqual(
    body.errors.map((error: { pointer: string }) => error.pointer),
    ["#/amountCents", "#/reference"],
  );
  for (const error of body.errors) assert.equal(typeof error.detail, "string");
});

test("one invalid field says so in the singular", async (t) => {
  const { withdraw } = await start(t);
  const body = problem(await withdraw("acc-1", { reference: "no amount" }), 400);
  assert.equal(body.detail, "the request has 1 invalid field");
  assert.equal(body.errors[0].pointer, "#/amountCents");
});

test("malformed JSON is a 400 problem", async (t) => {
  const { withdraw } = await start(t);
  problem(await withdraw("acc-1", '{"amountCents": '), 400);
});

test("an unknown path is a 404 problem", async (t) => {
  const { send } = await start(t);
  problem(await send("GET", "/no/such/thing"), 404);
});

test("a bug is a 500 problem that leaks nothing", async (t) => {
  const { withdraw } = await start(t);
  const answer = await withdraw("acc-1", { amountCents: 666, reference: "the bug" });
  const body = problem(answer, 500);
  assert.equal(body.title, "Internal Server Error");
  assert.equal(body.detail, "an unexpected error occurred");
  assert.equal(body.instance, "/accounts/acc-1/withdrawals");
  assert.doesNotMatch(answer.text, /10\.0\.3\.7|Ledger|TypeError/);
});
