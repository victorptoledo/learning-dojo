import { createHmac } from "node:crypto";
import { BackgroundJobs, type Partner, Ticker, WebhookSender } from "./services.ts";

const RETRY_DELAYS = [10_000, 20_000, 40_000, 80_000];

/** Signed webhooks (Standard Webhooks), delivered at least once with exponential backoff. */
export class WebhookPublisher {
  readonly #sender: WebhookSender;
  readonly #jobs: BackgroundJobs;
  readonly #ticker: Ticker;
  #events = 0;

  constructor(sender: WebhookSender, jobs: BackgroundJobs, ticker: Ticker) {
    this.#sender = sender;
    this.#jobs = jobs;
    this.#ticker = ticker;
  }

  async publish(partner: Partner, type: string, data: object): Promise<void> {
    const id = `evt_${++this.#events}`;
    const body = JSON.stringify({ id, type, createdAt: this.#ticker.now().toISOString(), data });
    await this.#attempt(partner, id, body, 0);
  }

  async #attempt(partner: Partner, id: string, body: string, retries: number): Promise<void> {
    const timestamp = Math.floor(this.#ticker.now().getTime() / 1000);
    const headers = {
      "content-type": "application/json",
      "webhook-id": id,
      "webhook-timestamp": String(timestamp),
      "webhook-signature": sign(partner.webhookSecret, `${id}.${timestamp}.${body}`),
    };
    const status = await this.#sender.deliver(partner.id, headers, body);
    const delay = RETRY_DELAYS[retries];
    if ((status < 200 || status > 299) && delay !== undefined) {
      this.#jobs.schedule(delay, () => this.#attempt(partner, id, body, retries + 1));
    }
  }
}

/** `content` is "<id>.<timestamp>.<body>", with the exact body you send. */
function sign(secret: string, content: string): string {
  const key = Buffer.from(secret.replace(/^whsec_/, ""), "base64");
  return `v1,${createHmac("sha256", key).update(content).digest("base64")}`;
}
