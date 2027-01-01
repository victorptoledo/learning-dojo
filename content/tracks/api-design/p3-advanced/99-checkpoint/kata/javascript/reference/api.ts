import { RateLimiter, partnerAccess } from "./access.ts";
import { type Export, Exports } from "./exports.ts";
import { HttpError, type Reply, Router, readJson } from "./http.ts";
import { toProblem } from "./problems.ts";
import type { Services } from "./services.ts";
import { WebhookPublisher } from "./webhooks.ts";

const POLL_SECONDS = "5";
const DATASETS = ["orders", "customers", "invoices"];
const FORMATS = ["csv", "ndjson"];

interface ExportRequest {
  readonly dataset: string;
  readonly format: string;
}

function parseExport(body: unknown): ExportRequest {
  const { dataset, format } = Object(body);
  if (!DATASETS.includes(dataset) || !FORMATS.includes(format)) {
    throw new HttpError(400, `send a dataset (${DATASETS.join(", ")}) and a format (${FORMATS.join(", ")})`);
  }
  return { dataset, format };
}

/** The wire format: fields without a value are left out. */
const view = ({ id, dataset, format, status, resultUrl, error }: Export) => ({
  id,
  dataset,
  format,
  status,
  resultUrl,
  error,
});

/** Exports for partners: started with 202, polled on their status resource. */
export function createApi({ ticker, jobs, partners, exporter, sender }: Services): Router {
  const guarded = partnerAccess(partners, new RateLimiter(ticker));
  const exports = new Exports(exporter, jobs, new WebhookPublisher(sender, jobs, ticker));
  return new Router()
    .onError(toProblem)
    .on(
      "POST",
      "/exports",
      guarded("exports:write", (request, partner) => {
        const started = exports.start(partner, parseExport(readJson(request)));
        const headers = { Location: `/exports/${started.id}`, "Retry-After": POLL_SECONDS };
        return { status: 202, headers, body: view(started) };
      }),
    )
    .on(
      "GET",
      "/exports/:id",
      guarded("exports:read", ({ params }, partner) => {
        const found = exports.find(partner, params.id);
        const reply: Reply = { status: 200, body: view(found) };
        return found.status === "RUNNING" ? { ...reply, headers: { "Retry-After": POLL_SECONDS } } : reply;
      }),
    );
}
