/** Connects the parts of one instance of the API. Written for you. */
import { setTimeout as sleepFor } from "node:timers/promises";
import { AccountService } from "./accountService.ts";
import { createApi } from "./api.ts";
import type { Database } from "./database.ts";
import { EntrySearch } from "./entrySearch.ts";
import type { Router } from "./http.ts";
import type { RateProvider } from "./rateProvider.ts";
import { CircuitBreaker, RetryPolicy } from "./resilience.ts";
import { ResilientRates } from "./resilientRates.ts";
import { SloTracker } from "./slo.ts";

export function build(
  database: Database,
  provider: RateProvider,
  now: () => number = Date.now,
  sleep: (ms: number) => Promise<unknown> = (ms) => sleepFor(ms),
): Router {
  const retry = new RetryPolicy(3, 100, 2, 1000);
  const breaker = new CircuitBreaker(5, 30_000, now);
  const rates = new ResilientRates(provider, retry, breaker, sleep, database);
  return createApi(new AccountService(database, new EntrySearch(database), rates), new SloTracker(now));
}
