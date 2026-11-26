// These tests describe the design you are refactoring towards, so they do not type-check
// until the ports and adapters exist (see README.md).
import assert from "node:assert/strict";
import { test } from "node:test";
import { InMemoryBank } from "../adapters/inMemoryBank.ts";
import { LegacyFxRates } from "../adapters/legacyFxRates.ts";
import { Account, type Transfer } from "../domain/model.ts";
import { TransferService } from "../domain/transferService.ts";
import { LegacyFxFeed } from "../legacy/fxFeed.ts";

test("money moves between accounts in the same currency", () => {
  const bank = new InMemoryBank();
  bank.open(new Account("a", "EUR", 10_000));
  bank.open(new Account("b", "EUR", 0));
  const log: Transfer[] = [];
  const service = new TransferService(bank, { rate: () => 1 }, bank, { record: (transfer) => void log.push(transfer) });

  service.transfer("a", "b", 2_500);

  assert.equal(bank.find("a")?.balanceCents, 7_500);
  assert.equal(bank.find("b")?.balanceCents, 2_500);
  assert.equal(log.length, 1);
});

test("the legacy feed hides behind an anti-corruption layer", () => {
  assert.equal(new LegacyFxRates(new LegacyFxFeed()).rate("EUR", "USD"), 1.0842);
});

test("a failed transfer changes nothing", () => {
  const bank = new InMemoryBank();
  bank.open(new Account("a", "EUR", 10_000));
  const service = new TransferService(bank, { rate: () => 1 }, bank, { record: () => {} });
  assert.throws(() => service.transfer("a", "nobody", 100), RangeError);
  assert.equal(bank.find("a")?.balanceCents, 10_000);
});
