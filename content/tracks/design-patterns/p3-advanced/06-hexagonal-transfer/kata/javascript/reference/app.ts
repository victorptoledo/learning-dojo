// The composition root: the only module that knows both the domain and the adapters.
import { ConsoleTransferLog } from "./adapters/consoleTransferLog.ts";
import type { InMemoryBank } from "./adapters/inMemoryBank.ts";
import { LegacyFxRates } from "./adapters/legacyFxRates.ts";
import { TransferService } from "./domain/transferService.ts";
import type { LegacyFxFeed } from "./legacy/fxFeed.ts";

export function transferService(bank: InMemoryBank, feed: LegacyFxFeed): TransferService {
  return new TransferService(bank, new LegacyFxRates(feed), bank, new ConsoleTransferLog());
}
