import assert from "node:assert/strict";
import { readdirSync } from "node:fs";
import { test } from "node:test";
import { InMemoryBank } from "../adapters/inMemoryBank.ts";
import { LegacyFxRates } from "../adapters/legacyFxRates.ts";
import { transferService } from "../app.ts";
import { Account, InsufficientFundsError, RateUnavailableError, type Transfer } from "../domain/model.ts";
import type { Accounts, ExchangeRates, TransferLog } from "../domain/ports.ts";
import { TransferService } from "../domain/transferService.ts";
import { LegacyFxFeed } from "../legacy/fxFeed.ts";
import { code, rawSource } from "./support.ts";

function setUp() {
  const bank = new InMemoryBank();
  const log: Transfer[] = [];
  const record: TransferLog = { record: (transfer) => void log.push(transfer) };
  const service = new TransferService(bank, new LegacyFxRates(new LegacyFxFeed()), bank, record);
  const balance = (id: string) => bank.find(id)?.balanceCents;
  return { bank, log, record, service, balance };
}

test("transfers convert with the rate of the feed", () => {
  const { bank, log, service, balance } = setUp();
  bank.open(new Account("eur", "EUR", 50_000));
  bank.open(new Account("usd", "USD", 0));
  const transfer = service.transfer("eur", "usd", 10_000);
  assert.deepEqual(transfer, { from: "eur", to: "usd", debitedCents: 10_000, creditedCents: 10_842, rate: 1.0842 });
  assert.deepEqual([balance("eur"), balance("usd")], [40_000, 10_842]);
  assert.deepEqual(log, [transfer]);
});

test("the anti-corruption layer inverts one-way pairs and translates errors", () => {
  const rates = new LegacyFxRates(new LegacyFxFeed());
  assert.equal(rates.rate("GBP", "EUR"), 1.165);
  assert.equal(rates.rate("USD", "EUR"), 0.922339);
  assert.equal(rates.rate("EUR", "GBP"), 0.858369);
  assert.throws(() => rates.rate("EUR", "JPY"), RateUnavailableError);
});

test("the inverse rate brings the money back", () => {
  const { bank, service, balance } = setUp();
  bank.open(new Account("usd", "USD", 10_842));
  bank.open(new Account("eur", "EUR", 0));
  service.transfer("usd", "eur", 10_842);
  assert.equal(balance("eur"), 10_000);
});

test("same-currency transfers never ask for a rate", () => {
  const { bank, record, balance } = setUp();
  bank.open(new Account("a", "EUR", 1_000));
  bank.open(new Account("b", "EUR", 0));
  const noRates: ExchangeRates = { rate: () => assert.fail("no rate needed for EUR to EUR") };
  new TransferService(bank, noRates, bank, record).transfer("a", "b", 999);
  assert.deepEqual([balance("a"), balance("b")], [1, 999]);
});

test("a failed transfer leaves every balance alone", () => {
  const { bank, log, service, balance } = setUp();
  bank.open(new Account("eur", "EUR", 1_000));
  bank.open(new Account("jpy", "JPY", 0));
  bank.open(new Account("eur2", "EUR", 0));
  assert.throws(() => service.transfer("eur", "jpy", 100), RateUnavailableError);
  assert.throws(() => service.transfer("eur", "eur2", 5_000), InsufficientFundsError);
  assert.throws(() => service.transfer("eur", "ghost", 100), { name: "RangeError", message: "unknown account: ghost" });
  assert.throws(() => service.transfer("eur", "eur", 100), RangeError);
  assert.throws(() => service.transfer("eur", "jpy", 0), RangeError);
  assert.deepEqual([balance("eur"), balance("jpy"), balance("eur2")], [1_000, 0, 0]);
  assert.deepEqual(log, [], "only committed transfers are logged");
});

test("the unit of work rolls back a half-written transfer", () => {
  const { bank, log, record, balance } = setUp();
  bank.open(new Account("a", "EUR", 1_000));
  bank.open(new Account("b", "EUR", 0));
  let saves = 0;
  const failsOnSecondSave: Accounts = {
    find: (id) => bank.find(id),
    save: (account) => {
      if (++saves === 2) throw new Error("disk full");
      bank.save(account);
    },
  };
  assert.throws(() => new TransferService(failsOnSecondSave, { rate: () => 1 }, bank, record).transfer("a", "b", 400), /disk full/);
  assert.equal(balance("a"), 1_000, "the first save must be rolled back by the transaction");
  assert.equal(balance("b"), 0);
  assert.deepEqual(log, []);
});

test("the composition root wires the real adapters", () => {
  const { bank, balance } = setUp();
  bank.open(new Account("eur", "EUR", 100));
  bank.open(new Account("usd", "USD", 0));
  const transfer = transferService(bank, new LegacyFxFeed()).transfer("eur", "usd", 100);
  assert.equal(transfer.creditedCents, 108);
  assert.equal(balance("usd"), 108);
});

test("accounts are values", () => {
  const account = new Account("x", "EUR", 100);
  assert.deepEqual(account.withdraw(60), new Account("x", "EUR", 40));
  assert.deepEqual(account, new Account("x", "EUR", 100));
  assert.throws(() => account.withdraw(101), InsufficientFundsError);
  assert.ok(Object.isFrozen(account), "an Account should be frozen");
});

test("structure: the service depends on ports only", () => {
  const { bank, record } = setUp();
  const rates: ExchangeRates = { rate: () => 1 };
  const held = Object.values(new TransferService(bank, rates, bank, record));
  assert.ok(
    held.length === 4 && held.filter((value) => value === bank).length === 2 && held.includes(rates) && held.includes(record),
    "TransferService should hold its four ports and nothing else",
  );
  for (const port of ["Accounts", "ExchangeRates", "Transactions", "TransferLog"]) {
    assert.match(code("domain/ports.ts"), new RegExp(`interface\\s+${port}\\b`), `${port} must be an interface (a port) in domain/ports.ts`);
  }
});

const sources = (folder: string) =>
  (readdirSync(new URL(`../${folder}`, import.meta.url), { recursive: true }) as string[])
    .map((file) => file.replaceAll("\\", "/"))
    .filter((file) => file.endsWith(".ts"))
    .map((file) => (folder === "." ? file : `${folder}/${file}`));

test("structure: the domain knows no adapter and no legacy code", () => {
  const domain = sources("domain");
  assert.ok(domain.length >= 4, "expected the model, the ports and the service in domain/");
  for (const file of domain) {
    const text = code(file);
    assert.doesNotMatch(rawSource(file), /from\s+["']\.\.\/(adapters|legacy|app)/, `${file} must not depend on the adapters, the legacy feed or the app`);
    assert.doesNotMatch(text, /\b(InMemoryBank|LegacyFxFeed)\b/, `${file} names an adapter`);
    assert.doesNotMatch(text, /\bconsole\./, `${file} must not print: that is an adapter's job`);
  }
  for (const file of sources(".")) {
    if (file.startsWith("adapters/") || file.startsWith("legacy/") || file.startsWith("tests/") || file.startsWith("node_modules/") || file === "app.ts") {
      continue;
    }
    assert.doesNotMatch(code(file), /\bLegacyFxFeed\b/, `${file}: only the adapters and app.ts may know the feed`);
  }
});
