/**
 * What the exports API works with: the clock, background jobs, partners, the exporter and the
 * webhook client. Written for you.
 */
import { createHash, randomBytes } from "node:crypto";

export interface Services {
  readonly ticker: Ticker;
  readonly jobs: BackgroundJobs;
  readonly partners: Partners;
  readonly exporter: Exporter;
  readonly sender: WebhookSender;
}

/** The current time, which the tests can move forward. */
export class Ticker {
  #now = Date.parse("2026-06-01T09:00:00Z");

  now(): Date {
    return new Date(this.#now);
  }

  advance(milliseconds: number): void {
    this.#now += milliseconds;
  }
}

export type Task = () => void | Promise<void>;

/**
 * Work that happens after the request has been answered. In a real service a worker pool would pick
 * jobs up; here the tests call runDue() to let the background work run, and move the ticker forward
 * to make delayed jobs due.
 */
export class BackgroundJobs {
  readonly #ticker: Ticker;
  #jobs: { readonly due: number; readonly task: Task }[] = [];

  constructor(ticker: Ticker) {
    this.#ticker = ticker;
  }

  /** Runs the task as soon as the workers get to it. */
  submit(task: Task): void {
    this.schedule(0, task);
  }

  /** Runs the task once this many milliseconds have passed on the ticker. */
  schedule(delay: number, task: Task): void {
    this.#jobs.push({ due: this.#ticker.now().getTime() + delay, task });
    this.#jobs.sort((a, b) => a.due - b.due);
  }

  /**
   * Runs every job that is due, earliest first, including the jobs they schedule that are already
   * due, and resolves to how many ran.
   */
  async runDue(): Promise<number> {
    let ran = 0;
    for (let [next] = this.#jobs; next && next.due <= this.#ticker.now().getTime(); [next] = this.#jobs) {
      this.#jobs.shift();
      await next.task();
      ran++;
    }
    return ran;
  }
}

export class ExportFailed extends Error {}

/**
 * Builds the export file. In production it takes minutes, which is why it must not run inside a
 * request; the tests count how often it runs. The invoices warehouse is offline, so every invoices
 * export fails.
 */
export class Exporter {
  runs = 0;

  /** Builds the file for this export and resolves to where it can be downloaded. */
  async run(exportId: string, dataset: string, format: string): Promise<string> {
    this.runs++;
    if (dataset === "invoices") throw new ExportFailed("the invoices warehouse is offline");
    return `https://files.dojo.example/exports/${exportId}.${format}`;
  }
}

/** A partner, the scopes its key grants and the secret its webhooks are signed with. */
export interface Partner {
  readonly id: string;
  readonly scopes: ReadonlySet<string>;
  readonly webhookSecret: string;
}

/** What a partner is given once, when it registers. */
export interface Credentials {
  readonly apiKey: string;
  readonly webhookSecret: string;
}

const hash = (apiKey: string) => createHash("sha256").update(apiKey).digest("hex");

/**
 * The partners and their API keys. Only a SHA-256 hash of each key is kept, as a key store should.
 * Two partners are seeded for trying the API by hand; the tests register their own.
 */
export class Partners {
  readonly #byKeyHash = new Map<string, Partner>();

  constructor() {
    const [acmeSecret, globexSecret] = [Buffer.from("acme webhook secret!"), Buffer.from("globex webhook secret")];
    this.#add("dk_test_acme_try_me_with_curl", "acme", ["exports:read", "exports:write"], acmeSecret);
    this.#add("dk_test_globex_read_only_key", "globex", ["exports:read"], globexSecret);
  }

  /** Registers a partner with these scopes and returns its new key and webhook secret. */
  register(partnerId: string, ...scopes: readonly string[]): Credentials {
    const apiKey = `dk_test_${randomBytes(16).toString("hex")}`;
    const { webhookSecret } = this.#add(apiKey, partnerId, scopes, randomBytes(24));
    return { apiKey, webhookSecret };
  }

  /** The partner this key belongs to, or undefined for an unknown key. */
  authenticate(apiKey: string): Partner | undefined {
    return this.#byKeyHash.get(hash(apiKey));
  }

  #add(apiKey: string, id: string, scopes: readonly string[], secret: Buffer): Partner {
    const partner = { id, scopes: new Set(scopes), webhookSecret: `whsec_${secret.toString("base64")}` };
    this.#byKeyHash.set(hash(apiKey), partner);
    return partner;
  }
}

/** One attempt to deliver a webhook, and the status the partner's endpoint answered. */
export interface Delivery {
  readonly partnerId: string;
  readonly headers: Readonly<Record<string, string>>;
  readonly body: string;
  readonly status: number;
}

/**
 * The outbound HTTP client that POSTs webhooks to each partner's registered endpoint. A fake: it
 * records every delivery, and the tests can make an endpoint answer 503 for a while.
 */
export class WebhookSender {
  readonly #deliveries: Delivery[] = [];
  readonly #failures = new Map<string, number>();

  /** POSTs the body with these headers to the partner's endpoint and resolves to its status. */
  async deliver(partnerId: string, headers: Readonly<Record<string, string>>, body: string): Promise<number> {
    const failures = this.#failures.get(partnerId) ?? 0;
    if (failures > 0) this.#failures.set(partnerId, failures - 1);
    const status = failures > 0 ? 503 : 204;
    this.#deliveries.push({ partnerId, headers: { ...headers }, body, status });
    return status;
  }

  /** Makes the partner's endpoint answer 503 to its next deliveries. */
  failNext(partnerId: string, times: number): void {
    this.#failures.set(partnerId, times);
  }

  /** Every delivery attempt to this partner, in order. */
  deliveriesTo(partnerId: string): Delivery[] {
    return this.#deliveries.filter((delivery) => delivery.partnerId === partnerId);
  }
}
