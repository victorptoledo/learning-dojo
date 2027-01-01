import type { Reply } from "./http.ts";
import { KeyMissing, KeyReused, RequestInProgress, type Ticker } from "./payments.ts";

export const KEPT_FOR_MS = 24 * 60 * 60 * 1000;
export const REPLAYED = "Idempotent-Replayed";

/** One key: the fingerprint of its request, when it was first used, and its reply once done. */
interface Slot {
  readonly fingerprint: string;
  readonly firstUsed: number;
  reply?: Reply;
}

/**
 * Makes a non-idempotent operation safe to retry: the first request with a key runs, later
 * requests with the same key get the first answer again.
 */
export class Idempotency {
  /** Tells the time. */
  readonly ticker: Ticker;
  readonly #slots = new Map<string, Slot>();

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
    if (!key?.trim()) throw new KeyMissing();
    const id = JSON.stringify([client, key]);
    const fingerprint = JSON.stringify([operation, request]);
    const now = this.ticker.now();
    const slot = this.#slots.get(id);
    if (!slot || now >= slot.firstUsed + KEPT_FOR_MS) {
      return this.#run(id, { fingerprint, firstUsed: now }, action);
    }
    if (slot.fingerprint !== fingerprint) throw new KeyReused(key);
    if (!slot.reply) throw new RequestInProgress(key);
    return { ...slot.reply, headers: { ...slot.reply.headers, [REPLAYED]: "true" } };
  }

  async #run(id: string, mine: Slot, action: () => Promise<Reply>): Promise<Reply> {
    this.#slots.set(id, mine); // before the first await: no other request can get in between
    try {
      const reply = await action();
      if (reply.status < 500) mine.reply = reply;
      return reply;
    } finally {
      // It threw or answered 5xx, so nothing happened: let the client retry.
      if (!mine.reply && this.#slots.get(id) === mine) this.#slots.delete(id);
    }
  }
}
