import type { Transfer } from "../domain/model.ts";
import type { TransferLog } from "../domain/ports.ts";

/** Driven adapter: prints transfers, as the old code did. */
export class ConsoleTransferLog implements TransferLog {
  record(transfer: Transfer): void {
    console.log(`transferred ${transfer.debitedCents} from ${transfer.from} to ${transfer.to}`);
  }
}
