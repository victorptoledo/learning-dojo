// The link page API on node:http alone: one page with a title and its links, edited as a
// whole, and a click counter per link. Errors are RFC 9457 problem details.
import { createServer, type IncomingMessage, type Server, type ServerResponse } from "node:http";

export interface Link {
  id: string;
  title: string;
  url: string;
  clicks: number;
}

export interface Page {
  title: string;
  links: Link[];
}

export interface FieldError {
  pointer: string;
  detail: string;
}

const MAX_BODY = 16384;

function send(res: ServerResponse, status: number, body?: unknown, type = "application/json"): void {
  if (body === undefined) {
    res.writeHead(status);
    res.end();
    return;
  }
  res.writeHead(status, { "content-type": type });
  res.end(JSON.stringify(body));
}

function problem(res: ServerResponse, status: number, title: string, extra: Record<string, unknown> = {}): void {
  send(res, status, { type: "about:blank", title, status, ...extra }, "application/problem+json");
}

async function readJson(req: IncomingMessage): Promise<unknown> {
  const chunks: Buffer[] = [];
  let size = 0;
  for await (const chunk of req) {
    size += (chunk as Buffer).length;
    if (size > MAX_BODY) {
      throw new Error("too large");
    }
    chunks.push(chunk as Buffer);
  }
  return JSON.parse(Buffer.concat(chunks).toString("utf8"));
}

function isHttpUrl(text: string): boolean {
  try {
    const url = new URL(text);
    return (url.protocol === "http:" || url.protocol === "https:") && url.hostname !== "";
  } catch {
    return false;
  }
}

function isText(value: unknown, max: number): value is string {
  return typeof value === "string" && value.trim().length > 0 && value.trim().length <= max;
}

/** Every problem with a PUT body, as JSON Pointers into it, in document order. */
export function validatePage(body: unknown, known: ReadonlySet<string>): FieldError[] {
  const errors: FieldError[] = [];
  if (typeof body !== "object" || body === null || Array.isArray(body)) {
    return [{ pointer: "", detail: "must be an object with title and links" }];
  }
  const page = body as Record<string, unknown>;
  if (!isText(page.title, 60)) {
    errors.push({ pointer: "/title", detail: "must be 1 to 60 characters" });
  }
  if (!Array.isArray(page.links)) {
    errors.push({ pointer: "/links", detail: "must be a list" });
    return errors;
  }
  if (page.links.length > 20) {
    errors.push({ pointer: "/links", detail: "at most 20 links" });
  }
  const seen = new Set<string>();
  page.links.forEach((item: unknown, index: number) => {
    const at = `/links/${index}`;
    if (typeof item !== "object" || item === null) {
      errors.push({ pointer: at, detail: "must be an object" });
      return;
    }
    const link = item as Record<string, unknown>;
    if (link.id !== undefined) {
      if (typeof link.id !== "string" || !known.has(link.id)) {
        errors.push({ pointer: `${at}/id`, detail: "is not a link of this page" });
      } else if (seen.has(link.id)) {
        errors.push({ pointer: `${at}/id`, detail: "appears twice" });
      } else {
        seen.add(link.id);
      }
    }
    if (!isText(link.title, 80)) {
      errors.push({ pointer: `${at}/title`, detail: "must be 1 to 80 characters" });
    }
    if (typeof link.url !== "string" || !isHttpUrl(link.url)) {
      errors.push({ pointer: `${at}/url`, detail: "must be an http or https URL" });
    }
  });
  return errors;
}

/** A new server for the API; the caller calls listen(). Each server keeps its own page. */
export function createApp(): Server {
  let page: Page = { title: "My links", links: [] };
  let nextId = 1;

  return createServer(async (req, res) => {
    const path = new URL(req.url ?? "/", "http://localhost").pathname;
    const method = req.method ?? "GET";
    if (path === "/api/page") {
      if (method === "GET") {
        send(res, 200, page);
        return;
      }
      if (method !== "PUT") {
        res.setHeader("allow", "GET, PUT");
        problem(res, 405, "Method Not Allowed");
        return;
      }
      let body: unknown;
      try {
        body = await readJson(req);
      } catch {
        problem(res, 400, "Bad Request", { detail: "the body is not JSON" });
        return;
      }
      const clicks = new Map(page.links.map((link) => [link.id, link.clicks]));
      const errors = validatePage(body, new Set(clicks.keys()));
      if (errors.length > 0) {
        problem(res, 400, "Invalid page", { errors });
        return;
      }
      const input = body as { title: string; links: { id?: string; title: string; url: string }[] };
      page = {
        title: input.title.trim(),
        links: input.links.map((link) => {
          const id = link.id ?? `l${nextId++}`;
          return { id, title: link.title.trim(), url: link.url, clicks: clicks.get(id) ?? 0 };
        }),
      };
      send(res, 200, page);
      return;
    }
    if (path === "/api/clicks") {
      if (method !== "POST") {
        res.setHeader("allow", "POST");
        problem(res, 405, "Method Not Allowed");
        return;
      }
      let body: unknown;
      try {
        body = await readJson(req);
      } catch {
        problem(res, 400, "Bad Request", { detail: "the body is not JSON" });
        return;
      }
      const id = (body as { id?: unknown } | null)?.id;
      const link = page.links.find((item) => item.id === id);
      if (!link) {
        problem(res, 404, "Not Found", { detail: "no such link" });
        return;
      }
      link.clicks += 1;
      send(res, 204);
      return;
    }
    problem(res, 404, "Not Found");
  });
}
