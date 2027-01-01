import { ApiProblem, TYPES } from "./problems.ts";
import { BackgroundJobs, ExportFailed, Exporter, type Partner } from "./services.ts";
import { WebhookPublisher } from "./webhooks.ts";

export interface Export {
  readonly id: string;
  readonly partner: Partner;
  readonly dataset: string;
  readonly format: string;
  readonly status: "RUNNING" | "SUCCEEDED" | "FAILED";
  readonly resultUrl?: string;
  readonly error?: { readonly type: string; readonly title: string; readonly detail: string };
}

/** Exports as long-running operations: created running, finished by a background job. */
export class Exports {
  readonly #exporter: Exporter;
  readonly #jobs: BackgroundJobs;
  readonly #webhooks: WebhookPublisher;
  readonly #exports = new Map<string, Export>();

  constructor(exporter: Exporter, jobs: BackgroundJobs, webhooks: WebhookPublisher) {
    this.#exporter = exporter;
    this.#jobs = jobs;
    this.#webhooks = webhooks;
  }

  start(partner: Partner, { dataset, format }: Pick<Export, "dataset" | "format">): Export {
    const started: Export = { id: `exp_${this.#exports.size + 1}`, partner, dataset, format, status: "RUNNING" };
    this.#exports.set(started.id, started);
    this.#jobs.submit(() => this.#finish(started));
    return started;
  }

  /** The partner's own export; someone else's is as unknown as one that does not exist. */
  find(partner: Partner, id: string): Export {
    const found = this.#exports.get(id);
    if (found?.partner.id !== partner.id) {
      throw new ApiProblem(404, "export-not-found", "Export not found", `no export ${id}`);
    }
    return found;
  }

  async #finish(running: Export): Promise<void> {
    const done = await this.#run(running);
    this.#exports.set(done.id, done);
    const { id: exportId, partner, status, resultUrl } = done;
    await this.#webhooks.publish(partner, `export.${status.toLowerCase()}`, { exportId, status, resultUrl });
  }

  async #run(running: Export): Promise<Export> {
    try {
      const resultUrl = await this.#exporter.run(running.id, running.dataset, running.format);
      return { ...running, status: "SUCCEEDED", resultUrl };
    } catch (error) {
      if (!(error instanceof ExportFailed)) throw error;
      const problem = { type: `${TYPES}export-failed`, title: "Export failed", detail: error.message };
      return { ...running, status: "FAILED", error: problem };
    }
  }
}
