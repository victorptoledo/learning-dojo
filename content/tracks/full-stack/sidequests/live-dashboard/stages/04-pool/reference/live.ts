// A live dashboard backend: configuration and readiness, what the browser saw, performance and a connection pool.
// The README of each stage lists the rules.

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

export interface SourceMap {
  version: 3;
  sources: string[];
  names: string[];
  mappings: string;
}

export interface Segment {
  column: number;
  source: number;
  line: number;
  sourceColumn: number;
  name?: number;
}

export interface Position {
  source: string;
  line: number;
  column: number;
  name: string | null;
}

const BASE64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

export function decodeVlq(text: string): number[] {
  const values: number[] = [];
  let value = 0;
  let shift = 0;
  for (const char of text) {
    const digit = BASE64.indexOf(char);
    if (digit < 0) throw new Error(`invalid base64 digit ${JSON.stringify(char)}`);
    value += (digit & 31) << shift;
    if (digit & 32) {
      shift += 5;
      continue;
    }
    values.push(value & 1 ? -(value >>> 1) : value >>> 1);
    value = 0;
    shift = 0;
  }
  if (shift !== 0) throw new Error("unterminated value");
  return values;
}

export function parseMappings(mappings: string): Segment[][] {
  const lines: Segment[][] = [];
  let source = 0;
  let line = 0;
  let sourceColumn = 0;
  let name = 0;
  for (const text of mappings.split(";")) {
    const segments: Segment[] = [];
    let column = 0;
    for (const part of text.split(",")) {
      if (!part) continue;
      const v = decodeVlq(part);
      if (v.length !== 1 && v.length !== 4 && v.length !== 5) throw new Error(`a segment has 1, 4 or 5 values, not ${v.length}`);
      column += v[0]!;
      if (v.length === 1) continue;
      source += v[1]!;
      line += v[2]!;
      sourceColumn += v[3]!;
      const segment: Segment = { column, source, line, sourceColumn };
      if (v.length === 5) {
        name += v[4]!;
        segment.name = name;
      }
      segments.push(segment);
    }
    lines.push(segments);
  }
  return lines;
}

export function originalPosition(map: SourceMap, line: number, column: number): Position | null {
  const segments = parseMappings(map.mappings)[line - 1] ?? [];
  let found: Segment | null = null;
  for (const segment of segments) {
    if (segment.column <= column - 1) found = segment;
  }
  if (!found) return null;
  return {
    source: map.sources[found.source]!,
    line: found.line + 1,
    column: found.sourceColumn + 1,
    name: found.name === undefined ? null : map.names[found.name]!,
  };
}

const FRAME = /^(\s*at )(?:(.*?) \()?(.+?):(\d+):(\d+)\)?$/;

export function symbolicate(stack: string, maps: Record<string, SourceMap>): string {
  return stack
    .split("\n")
    .map((frame) => {
      const m = FRAME.exec(frame);
      if (!m) return frame;
      const [, prefix, fn, file, line, column] = m;
      const map = maps[file!];
      const position = map ? originalPosition(map, Number(line), Number(column)) : null;
      if (!position) return frame;
      return `${prefix}${position.name ?? fn ?? "<anonymous>"} (${position.source}:${position.line}:${position.column})`;
    })
    .join("\n");
}

export interface ErrorReport {
  message: string;
  stack: string;
  release: string;
  page: string;
}

export interface ErrorGroup {
  fingerprint: string;
  count: number;
  releases: string[];
  pages: string[];
}

export function fingerprint(report: ErrorReport, maps: Record<string, SourceMap>): string {
  const message = report.message.replace(/"[^"]*"|'[^']*'/g, "<s>").replace(/\d+/g, "<n>");
  const top = symbolicate(report.stack, maps)
    .split("\n")
    .find((line) => FRAME.test(line));
  return `${message} @ ${top ? top.trim().replace(/^at /, "") : "<no frame>"}`;
}

export function groupErrors(reports: ErrorReport[], maps: Record<string, SourceMap>): ErrorGroup[] {
  const groups = new Map<string, { count: number; releases: Set<string>; pages: Set<string> }>();
  for (const report of reports) {
    const key = fingerprint(report, maps);
    const group = groups.get(key) ?? { count: 0, releases: new Set<string>(), pages: new Set<string>() };
    group.count++;
    group.releases.add(report.release);
    group.pages.add(report.page);
    groups.set(key, group);
  }
  return [...groups.entries()]
    .map(([key, g]) => ({ fingerprint: key, count: g.count, releases: [...g.releases].sort(), pages: [...g.pages].sort() }))
    .sort((a, b) => b.count - a.count || (a.fingerprint < b.fingerprint ? -1 : 1));
}

export type Vital = "LCP" | "INP" | "CLS";

export interface Beacon {
  page: string;
  device: "mobile" | "desktop";
  name: Vital;
  value: number;
}

export const THRESHOLDS: Record<Vital, [number, number]> = { LCP: [2500, 4000], INP: [200, 500], CLS: [0.1, 0.25] };

export interface VitalRow {
  page: string;
  device: string;
  name: Vital;
  p75: number;
  rating: "good" | "needs-improvement" | "poor";
  samples: number;
}

export function vitals(beacons: Beacon[]): VitalRow[] {
  const groups = new Map<string, Beacon[]>();
  for (const b of beacons) {
    const key = `${b.page}\u0000${b.device}\u0000${b.name}`;
    groups.set(key, [...(groups.get(key) ?? []), b]);
  }
  const rows: VitalRow[] = [];
  for (const list of groups.values()) {
    const values = list.map((b) => b.value).sort((a, b) => a - b);
    const p75 = values[Math.max(1, Math.ceil(0.75 * values.length)) - 1]!;
    const first = list[0]!;
    const [good, poor] = THRESHOLDS[first.name];
    rows.push({
      page: first.page,
      device: first.device,
      name: first.name,
      p75,
      rating: p75 <= good ? "good" : p75 <= poor ? "needs-improvement" : "poor",
      samples: values.length,
    });
  }
  const order: Vital[] = ["LCP", "INP", "CLS"];
  return rows.sort((a, b) =>
    a.page !== b.page ? (a.page < b.page ? -1 : 1)
    : a.device !== b.device ? (a.device < b.device ? -1 : 1)
    : order.indexOf(a.name) - order.indexOf(b.name));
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

export interface Connection {
  id: number;
  query(sql: string): Promise<unknown>;
  close(): void;
}

export class PoolTimeout extends Error {
  override name = "PoolTimeout";
}

export class ConnectionError extends Error {
  override name = "ConnectionError";
}

interface Waiter {
  resolve: (connection: Connection) => void;
  reject: (error: Error) => void;
  timer: ReturnType<typeof setTimeout>;
}

export interface PoolOptions {
  max: number;
  acquireTimeoutMs: number;
  idleMs: number;
}

export class Pool {
  private readonly open: () => Promise<Connection>;
  private readonly options: PoolOptions;
  private readonly now: () => number;
  private readonly idle: { connection: Connection; since: number }[] = [];
  private readonly waiters: Waiter[] = [];
  private total = 0;
  opened = 0;

  constructor(open: () => Promise<Connection>, options: PoolOptions, now: () => number) {
    if (options.max < 1) throw new RangeError("max must be at least 1");
    this.open = open;
    this.options = options;
    this.now = now;
  }

  async acquire(): Promise<Connection> {
    const idle = this.idle.pop();
    if (idle) return idle.connection;
    if (this.total < this.options.max) return this.create();
    return new Promise<Connection>((resolve, reject) => {
      const waiter: Waiter = {
        resolve,
        reject,
        timer: setTimeout(() => {
          this.waiters.splice(this.waiters.indexOf(waiter), 1);
          reject(new PoolTimeout(`no connection within ${this.options.acquireTimeoutMs} ms`));
        }, this.options.acquireTimeoutMs),
      };
      this.waiters.push(waiter);
    });
  }

  private async create(): Promise<Connection> {
    this.total++;
    try {
      const connection = await this.open();
      this.opened++;
      return connection;
    } catch (error) {
      this.total--;
      throw error;
    }
  }

  release(connection: Connection, broken = false): void {
    if (broken) {
      connection.close();
      this.total--;
      const waiter = this.waiters.shift();
      if (waiter) {
        clearTimeout(waiter.timer);
        this.create().then(waiter.resolve, waiter.reject);
      }
      return;
    }
    const waiter = this.waiters.shift();
    if (waiter) {
      clearTimeout(waiter.timer);
      waiter.resolve(connection);
      return;
    }
    this.idle.push({ connection, since: this.now() });
  }

  async use<T>(work: (connection: Connection) => Promise<T>): Promise<T> {
    const connection = await this.acquire();
    try {
      const result = await work(connection);
      this.release(connection);
      return result;
    } catch (error) {
      this.release(connection, error instanceof ConnectionError);
      throw error;
    }
  }

  evictIdle(): number {
    const limit = this.now() - this.options.idleMs;
    let evicted = 0;
    for (let i = this.idle.length - 1; i >= 0; i--) {
      const entry = this.idle[i]!;
      if (entry.since <= limit) {
        entry.connection.close();
        this.idle.splice(i, 1);
        this.total--;
        evicted++;
      }
    }
    return evicted;
  }

  stats(): { open: number; idle: number; waiting: number } {
    return { open: this.total, idle: this.idle.length, waiting: this.waiters.length };
  }
}

export function poolSize(databaseMax: number, reserved: number, instances: number): number {
  const size = Math.floor((databaseMax - reserved) / instances);
  if (size < 1) throw new RangeError(`${instances} instances cannot share ${databaseMax - reserved} connections`);
  return size;
}
