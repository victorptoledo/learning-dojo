import { HttpError, Router, readJson } from "./http.ts";
import { toProblem } from "./problems.ts";
import type { Services } from "./services.ts";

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

/**
 * The first version, written in a hurry: the key travels in the query string, the export runs
 * inside the request (minutes, in production), and any partner can read any export.
 */
export function createApi({ partners, exporter }: Services): Router {
  const exports = new Map<string, object>();
  return new Router()
    .onError(toProblem)
    .on("POST", "/exports", async (request) => {
      const key = request.url.searchParams.get("apiKey") ?? "";
      if (!partners.authenticate(key)) throw new HttpError(401, "unknown key");
      const { dataset, format } = parseExport(readJson(request));
      const id = `exp_${exports.size + 1}`;
      const resultUrl = await exporter.run(id, dataset, format);
      const body = { id, dataset, format, status: "SUCCEEDED", resultUrl };
      exports.set(id, body);
      return { status: 200, body };
    })
    .on("GET", "/exports/:id", ({ params }) => {
      const body = exports.get(params.id);
      if (!body) throw new HttpError(404, "not found");
      return { status: 200, body };
    });
}
