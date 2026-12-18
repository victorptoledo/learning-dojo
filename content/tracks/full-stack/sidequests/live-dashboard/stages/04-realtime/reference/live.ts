// A live dashboard backend: configuration and readiness, observability, performance and real time.
// The README of each stage lists the rules.

import { createServer, type IncomingMessage, type Server, type ServerResponse } from "node:http";

export type FieldType = "string" | "int" | "bool" | "url";

export interface FieldSpec {
  type: FieldType;
  required?: boolean;
  default?: string;
  secret?: boolean;
}

export type Config = Record<string, string | number | boolean>;

export class ConfigError extends Error {
  readonly problems: string[];

  constructor(problems: string[]) {
    super(`invalid configuration:\n${problems.join("\n")}`);
    this.problems = problems;
  }
}

function parseField(key: string, spec: FieldSpec, raw: string, problems: string[]): string | number | boolean | undefined {
  switch (spec.type) {
    case "string":
      return raw;
    case "int": {
      if (!/^-?\d+$/.test(raw)) {
        problems.push(`${key}: not an integer: ${raw}`);
        return undefined;
      }
      return Number.parseInt(raw, 10);
    }
    case "bool": {
      const value = raw.toLowerCase();
      if (value === "true" || value === "1") return true;
      if (value === "false" || value === "0") return false;
      problems.push(`${key}: not a boolean: ${raw}`);
      return undefined;
    }
    case "url": {
      let url: URL;
      try {
        url = new URL(raw);
      } catch {
        problems.push(`${key}: not a URL: ${raw}`);
        return undefined;
      }
      if (url.protocol !== "http:" && url.protocol !== "https:") {
        problems.push(`${key}: not a URL: ${raw}`);
        return undefined;
      }
      return raw;
    }
  }
}

export function loadConfig(spec: Record<string, FieldSpec>, env: Record<string, string | undefined>): Config {
  const config: Config = {};
  const problems: string[] = [];
  for (const key of Object.keys(spec).sort()) {
    const field = spec[key]!;
    const given = env[key];
    const raw = given === undefined || given === "" ? field.default : given;
    if (raw === undefined) {
      if (field.required) problems.push(`${key}: missing`);
      continue;
    }
    const value = parseField(key, field, raw, problems);
    if (value !== undefined) config[key] = value;
  }
  if (problems.length > 0) throw new ConfigError(problems);
  return config;
}

export function describeConfig(spec: Record<string, FieldSpec>, config: Config): string[] {
  return Object.keys(config)
    .sort()
    .map((key) => `${key}=${spec[key]?.secret ? "***" : String(config[key])}`);
}

export type CheckResult = "ok" | "timeout" | `failed: ${string}`;

export interface Readiness {
  ready: boolean;
  checks: Record<string, CheckResult>;
}

export async function checkReadiness(checks: Record<string, () => Promise<void>>, timeoutMs: number): Promise<Readiness> {
  const names = Object.keys(checks).sort();
  const results = await Promise.all(
    names.map(async (name): Promise<CheckResult> => {
      let timer: NodeJS.Timeout | undefined;
      const timeout = new Promise<CheckResult>((resolve) => {
        timer = setTimeout(() => resolve("timeout"), timeoutMs);
      });
      const run = checks[name]!().then(
        (): CheckResult => "ok",
        (error: unknown): CheckResult => `failed: ${error instanceof Error ? error.message : String(error)}`,
      );
      try {
        return await Promise.race([run, timeout]);
      } finally {
        clearTimeout(timer);
      }
    }),
  );
  const out: Record<string, CheckResult> = {};
  names.forEach((name, i) => {
    out[name] = results[i]!;
  });
  return { ready: results.every((r) => r === "ok"), checks: out };
}

export interface TraceContext {
  traceId: string;
  parentId: string;
  sampled: boolean;
}

export function parseTraceparent(header: string | undefined): TraceContext | null {
  if (header === undefined) return null;
  const match = /^([0-9a-f]{2})-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})$/.exec(header.trim());
  if (!match) return null;
  const [, version, traceId, parentId, flags] = match;
  if (version === "ff" || /^0+$/.test(traceId!) || /^0+$/.test(parentId!)) return null;
  return { traceId: traceId!, parentId: parentId!, sampled: (Number.parseInt(flags!, 16) & 1) === 1 };
}

export function childTraceparent(parent: TraceContext | null, spanId: string, newTraceId: string): string {
  const traceId = parent?.traceId ?? newTraceId;
  const sampled = parent ? parent.sampled : true;
  return `00-${traceId}-${spanId}-${sampled ? "01" : "00"}`;
}

export type Level = "debug" | "info" | "warn" | "error";

export interface Logger {
  log(level: Level, msg: string, fields?: Record<string, unknown>): void;
  child(fields: Record<string, unknown>): Logger;
}

const SENSITIVE = /password|token|secret|authorization|cookie/i;

function redact(fields: Record<string, unknown>): Record<string, unknown> {
  const out: Record<string, unknown> = {};
  for (const [key, value] of Object.entries(fields)) {
    out[key] = SENSITIVE.test(key) ? "[redacted]" : value;
  }
  return out;
}

export function createLogger(
  write: (line: string) => void,
  now: () => Date,
  minLevel: Level = "info",
  context: Record<string, unknown> = {},
): Logger {
  const order: Level[] = ["debug", "info", "warn", "error"];
  return {
    log(level, msg, fields = {}) {
      if (order.indexOf(level) < order.indexOf(minLevel)) return;
      write(JSON.stringify({ time: now().toISOString(), level, msg, ...redact(context), ...redact(fields) }));
    },
    child(fields) {
      return createLogger(write, now, minLevel, { ...context, ...fields });
    },
  };
}

export class Histogram {
  readonly buckets: number[];
  readonly counts: number[];
  count = 0;
  sum = 0;

  constructor(buckets: number[]) {
    if (buckets.length === 0 || buckets.some((b, i) => i > 0 && b <= buckets[i - 1]!)) {
      throw new Error("buckets must be increasing");
    }
    this.buckets = [...buckets];
    this.counts = buckets.map(() => 0);
  }

  observe(value: number): void {
    this.count++;
    this.sum += value;
    this.buckets.forEach((le, i) => {
      if (value <= le) this.counts[i]!++;
    });
  }

  quantile(q: number): number {
    if (this.count === 0) return Number.NaN;
    const rank = q * this.count;
    for (let i = 0; i < this.buckets.length; i++) {
      const cumulative = this.counts[i]!;
      if (cumulative >= rank) {
        const lower = i === 0 ? 0 : this.buckets[i - 1]!;
        const below = i === 0 ? 0 : this.counts[i - 1]!;
        const inBucket = cumulative - below;
        return lower + (this.buckets[i]! - lower) * ((rank - below) / inBucket);
      }
    }
    return this.buckets[this.buckets.length - 1]!;
  }
}

export interface RouteStats {
  requests: number;
  errors: number;
  errorRatio: number;
  p95: number;
}

export class RedMetrics {
  private readonly routes = new Map<string, { requests: number; errors: number; latency: Histogram }>();
  private readonly buckets: number[];

  constructor(buckets: number[]) {
    this.buckets = buckets;
  }

  record(route: string, status: number, ms: number): void {
    let entry = this.routes.get(route);
    if (!entry) {
      entry = { requests: 0, errors: 0, latency: new Histogram(this.buckets) };
      this.routes.set(route, entry);
    }
    entry.requests++;
    if (status >= 500) entry.errors++;
    entry.latency.observe(ms);
  }

  snapshot(): Record<string, RouteStats> {
    const out: Record<string, RouteStats> = {};
    for (const route of [...this.routes.keys()].sort()) {
      const e = this.routes.get(route)!;
      out[route] = {
        requests: e.requests,
        errors: e.errors,
        errorRatio: e.errors / e.requests,
        p95: Math.round(e.latency.quantile(0.95) * 10) / 10,
      };
    }
    return out;
  }
}

export type ResourceType = "document" | "script" | "style" | "image" | "font";

export interface Resource {
  url: string;
  type: ResourceType;
  bytes: number;
}

export interface BudgetViolation {
  type: ResourceType | "total";
  used: number;
  budget: number;
  over: number;
}

export function checkBudget(resources: Resource[], budget: Partial<Record<ResourceType | "total", number>>): BudgetViolation[] {
  const used = new Map<ResourceType | "total", number>();
  for (const r of resources) {
    used.set(r.type, (used.get(r.type) ?? 0) + r.bytes);
    used.set("total", (used.get("total") ?? 0) + r.bytes);
  }
  const violations: BudgetViolation[] = [];
  for (const [type, limit] of Object.entries(budget) as [ResourceType | "total", number][]) {
    const u = used.get(type) ?? 0;
    if (u > limit) violations.push({ type, used: u, budget: limit, over: u - limit });
  }
  return violations.sort((a, b) => b.over - a.over || a.type.localeCompare(b.type));
}

export interface Timing {
  name: string;
  dur?: number;
  desc?: string;
}

export function formatServerTiming(entries: Timing[]): string {
  return entries
    .map((e) => {
      if (!/^[A-Za-z0-9_-]+$/.test(e.name)) throw new Error(`bad metric name ${e.name}`);
      let part = e.name;
      if (e.dur !== undefined) part += `;dur=${Math.round(e.dur * 10) / 10}`;
      if (e.desc !== undefined) part += `;desc="${e.desc.replace(/["\\]/g, "\\$&")}"`;
      return part;
    })
    .join(", ");
}

export function parseServerTiming(header: string): Timing[] {
  const out: Timing[] = [];
  const re = /\s*([A-Za-z0-9_-]+)((?:\s*;\s*[a-z]+=(?:"(?:[^"\\]|\\.)*"|[^,;]*))*)\s*(?:,|$)/gy;
  let match: RegExpExecArray | null;
  while (re.lastIndex < header.length && (match = re.exec(header)) !== null) {
    const timing: Timing = { name: match[1]! };
    const params = /;\s*([a-z]+)=("(?:[^"\\]|\\.)*"|[^,;]*)/g;
    let p: RegExpExecArray | null;
    while ((p = params.exec(match[2]!)) !== null) {
      const raw = p[2]!.trim();
      const value = raw.startsWith('"') ? raw.slice(1, -1).replace(/\\(.)/g, "$1") : raw;
      if (p[1] === "dur") timing.dur = Number(value);
      if (p[1] === "desc") timing.desc = value;
    }
    out.push(timing);
    if (match[0] === "") break;
  }
  return out;
}

export function slowest(header: string): Timing | null {
  let best: Timing | null = null;
  for (const t of parseServerTiming(header)) {
    if (t.dur !== undefined && (best === null || t.dur > best.dur!)) best = t;
  }
  return best;
}

export function cached<T>(load: (key: string) => Promise<T>, ttlMs: number, now: () => number): (key: string) => Promise<T> {
  const fresh = new Map<string, { value: T; at: number }>();
  const inFlight = new Map<string, Promise<T>>();
  return (key) => {
    const hit = fresh.get(key);
    if (hit && now() - hit.at < ttlMs) return Promise.resolve(hit.value);
    const pending = inFlight.get(key);
    if (pending) return pending;
    const promise = load(key).then(
      (value) => {
        fresh.set(key, { value, at: now() });
        inFlight.delete(key);
        return value;
      },
      (error: unknown) => {
        inFlight.delete(key);
        throw error;
      },
    );
    inFlight.set(key, promise);
    return promise;
  };
}

export interface SseEvent {
  id?: string;
  event?: string;
  data: string;
  retry?: number;
}

export function formatEvent(e: SseEvent): string {
  for (const field of [e.id, e.event]) {
    if (field !== undefined && /[\r\n]/.test(field)) throw new Error("id and event cannot contain a line break");
  }
  let text = "";
  if (e.id !== undefined) text += `id: ${e.id}\n`;
  if (e.event !== undefined) text += `event: ${e.event}\n`;
  if (e.retry !== undefined) text += `retry: ${e.retry}\n`;
  for (const line of e.data.split(/\r\n|\r|\n/)) text += `data: ${line}\n`;
  return `${text}\n`;
}

export interface Published {
  id: number;
  event: string;
  data: string;
}

export class EventHub {
  private nextId = 1;
  private readonly buffer: Published[] = [];
  private readonly listeners = new Set<(e: Published) => void>();
  private readonly bufferSize: number;

  constructor(bufferSize: number) {
    this.bufferSize = bufferSize;
  }

  publish(event: string, data: unknown): Published {
    const e: Published = { id: this.nextId++, event, data: JSON.stringify(data) };
    this.buffer.push(e);
    if (this.buffer.length > this.bufferSize) this.buffer.shift();
    for (const listener of this.listeners) listener(e);
    return e;
  }

  since(lastId: number): Published[] | null {
    if (lastId >= this.nextId - 1) return [];
    const oldest = this.buffer[0]?.id ?? this.nextId;
    if (lastId < oldest - 1) return null;
    return this.buffer.filter((e) => e.id > lastId);
  }

  subscribe(listener: (e: Published) => void): () => void {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  get subscribers(): number {
    return this.listeners.size;
  }
}

export function createSseServer(hub: EventHub, options: { heartbeatMs: number; retryMs: number }): Server {
  return createServer((req: IncomingMessage, res: ServerResponse) => {
    const path = new URL(req.url ?? "/", "http://localhost").pathname;
    if (path !== "/events") {
      res.writeHead(404, { "content-type": "text/plain; charset=utf-8" }).end("not found\n");
      return;
    }
    if (req.method !== "GET") {
      res.writeHead(405, { allow: "GET" }).end();
      return;
    }
    res.writeHead(200, {
      "content-type": "text/event-stream; charset=utf-8",
      "cache-control": "no-cache",
      connection: "keep-alive",
      "x-accel-buffering": "no",
    });
    res.write(`retry: ${options.retryMs}\n\n`);
    const send = (e: Published) => res.write(formatEvent({ id: String(e.id), event: e.event, data: e.data }));
    const header = req.headers["last-event-id"];
    if (typeof header === "string" && /^\d+$/.test(header)) {
      const missed = hub.since(Number(header));
      if (missed === null) res.write(formatEvent({ event: "reset", data: "{}" }));
      else missed.forEach(send);
    }
    const unsubscribe = hub.subscribe(send);
    const heartbeat = setInterval(() => res.write(": ping\n\n"), options.heartbeatMs);
    req.on("close", () => {
      clearInterval(heartbeat);
      unsubscribe();
    });
  });
}
