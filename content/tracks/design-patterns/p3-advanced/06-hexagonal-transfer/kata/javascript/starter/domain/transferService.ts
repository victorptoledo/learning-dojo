import { ACCOUNTS } from "../adapters/inMemoryBank.ts";
import { LegacyFxFeed } from "../legacy/fxFeed.ts";
import { InsufficientFundsError, RateUnavailableError } from "./model.ts";
import { roundHalfEven } from "./rounding.ts";

/**
 * Moves money between accounts. The domain reaches straight into the global account map, the
 * 2009 rate feed and the console, and it debits before it has checked everything: a transfer
 * to an unknown account, or between currencies without a rate, loses the money.
 */
export class TransferService {
  transfer(fromId: string, toId: string, cents: number): void {
    const from = ACCOUNTS.get(fromId);
    if (from === undefined) {
      throw new RangeError(`unknown account: ${fromId}`);
    }
    if (from.balanceCents < cents) {
      throw new InsufficientFundsError(`insufficient funds in ${fromId}`);
    }
    from.balanceCents -= cents;

    const to = ACCOUNTS.get(toId);
    if (to === undefined) {
      throw new RangeError(`unknown account: ${toId}`);
    }
    let credited = cents;
    if (from.currency !== to.currency) {
      const answer = new LegacyFxFeed().quote(from.currency + to.currency);
      if (answer === "N/A") {
        throw new RateUnavailableError(`${from.currency} to ${to.currency}`);
      }
      credited = roundHalfEven(Number(answer.split("=")[1]) * cents);
    }
    to.balanceCents += credited;
    console.log(`transferred ${cents} ${from.currency} from ${fromId} to ${toId}`);
  }
}
