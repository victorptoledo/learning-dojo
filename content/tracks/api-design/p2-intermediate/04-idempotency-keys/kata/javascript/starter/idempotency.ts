import type { Reply } from "./http.ts";
import type { Ticker } from "./payments.ts";

export const KEPT_FOR_MS = 24 * 60 * 60 * 1000;
export const REPLAYED = "Idempotent-Replayed";

/**
 * Makes a non-idempotent operation safe to retry: the first request with a key runs, later
 * requests with the same key get the first answer again.
 */
export class Idempotency {
  /** Tells the time. */
  readonly ticker: Ticker;

  constructor(ticker: Ticker) {
    this.ticker = ticker;
  }

  /**
   * Runs `action` at most once per client and key.
   *
   * @param client who is calling (X-Api-Key): keys of different clients never clash
   * @param key the Idempotency-Key header, or undefined when the client sent none
   * @param operation the method and path, for example "POST /payments"
   * @param request the request body; the fields are always in the same order
   */
  async execute(
    client: string,
    key: string | undefined,
    operation: string,
    request: object,
    action: () => Promise<Reply>,
  ): Promise<Reply> {
    throw new Error("todo ");
  }
}
