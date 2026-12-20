// A release train: contracts, affected-only builds, infrastructure plans, feature flags and canaries.
// The README of each stage lists the rules.

export interface Request {
  method: string;
  path: string;
  body?: unknown;
}

export interface Response {
  status: number;
  body?: unknown;
}

export interface Interaction {
  description: string;
  request: Request;
  response: { status: number; body?: unknown };
}

export interface Verification {
  description: string;
  ok: boolean;
  problems: string[];
}

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function kind(value: unknown): string {
  if (value === null) return "null";
  if (Array.isArray(value)) return "array";
  return typeof value;
}

export function like(example: unknown): { $like: unknown } {
  return { $like: example };
}

export function eachLike(example: unknown, min = 1): { $eachLike: unknown; min: number } {
  return { $eachLike: example, min };
}

export function regex(pattern: string, example: string): { $regex: string; example: string } {
  return { $regex: pattern, example };
}

export function exampleOf(expected: unknown): unknown {
  if (Array.isArray(expected)) return expected.map(exampleOf);
  if (!isObject(expected)) return expected;
  if ("$like" in expected) return exampleOf(expected.$like);
  if ("$eachLike" in expected) {
    const min = typeof expected.min === "number" ? expected.min : 1;
    return Array.from({ length: min }, () => exampleOf(expected.$eachLike));
  }
  if ("$regex" in expected) return expected.example;
  const out: Record<string, unknown> = {};
  for (const [key, value] of Object.entries(expected)) out[key] = exampleOf(value);
  return out;
}

function sameShape(example: unknown, actual: unknown, path: string, problems: string[]): void {
  if (kind(example) !== kind(actual)) {
    problems.push(`${path}: expected ${kind(example)}, got ${kind(actual)}`);
    return;
  }
  if (isObject(example) && isObject(actual)) {
    for (const [key, value] of Object.entries(example)) {
      if (!(key in actual)) problems.push(`${path}.${key}: missing`);
      else sameShape(value, actual[key], `${path}.${key}`, problems);
    }
  } else if (Array.isArray(example) && Array.isArray(actual) && example.length > 0) {
    actual.forEach((item, i) => sameShape(example[0], item, `${path}[${i}]`, problems));
  }
}

export function matchBody(expected: unknown, actual: unknown, path = "$"): string[] {
  const problems: string[] = [];
  if (isObject(expected) && "$like" in expected) {
    sameShape(exampleOf(expected.$like), actual, path, problems);
  } else if (isObject(expected) && "$eachLike" in expected) {
    const min = typeof expected.min === "number" ? expected.min : 1;
    if (!Array.isArray(actual)) {
      problems.push(`${path}: expected array, got ${kind(actual)}`);
    } else {
      if (actual.length < min) problems.push(`${path}: expected at least ${min} items, got ${actual.length}`);
      actual.forEach((item, i) => problems.push(...matchBody(expected.$eachLike, item, `${path}[${i}]`)));
    }
  } else if (isObject(expected) && "$regex" in expected) {
    if (typeof actual !== "string" || !new RegExp(`^(?:${String(expected.$regex)})$`).test(actual)) {
      problems.push(`${path}: ${JSON.stringify(actual)} does not match /${String(expected.$regex)}/`);
    }
  } else if (isObject(expected)) {
    if (!isObject(actual)) {
      problems.push(`${path}: expected object, got ${kind(actual)}`);
    } else {
      for (const [key, value] of Object.entries(expected)) {
        if (!(key in actual)) problems.push(`${path}.${key}: missing`);
        else problems.push(...matchBody(value, actual[key], `${path}.${key}`));
      }
    }
  } else if (Array.isArray(expected)) {
    if (!Array.isArray(actual) || actual.length !== expected.length) {
      problems.push(`${path}: expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)}`);
    } else {
      expected.forEach((item, i) => problems.push(...matchBody(item, actual[i], `${path}[${i}]`)));
    }
  } else if (expected !== actual) {
    problems.push(`${path}: expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)}`);
  }
  return problems;
}

export async function verifyContract(interactions: Interaction[], handler: (request: Request) => Promise<Response>): Promise<Verification[]> {
  const results: Verification[] = [];
  for (const interaction of interactions) {
    const problems: string[] = [];
    try {
      const response = await handler(interaction.request);
      if (response.status !== interaction.response.status) {
        problems.push(`status: expected ${interaction.response.status}, got ${response.status}`);
      }
      if (interaction.response.body !== undefined) problems.push(...matchBody(interaction.response.body, response.body));
    } catch (error) {
      problems.push(`handler failed: ${error instanceof Error ? error.message : String(error)}`);
    }
    results.push({ description: interaction.description, ok: problems.length === 0, problems });
  }
  return results;
}

export interface Workspace {
  name: string;
  dir: string;
  tags: string[];
  dependsOn: string[];
}

export interface BoundaryRule {
  from: string;
  allow: string[];
}

export function owner(workspaces: Workspace[], file: string): string | null {
  let best: Workspace | null = null;
  for (const ws of workspaces) {
    if (file.startsWith(`${ws.dir}/`) && (best === null || ws.dir.length > best.dir.length)) best = ws;
  }
  return best === null ? null : best.name;
}

export function buildOrder(workspaces: Workspace[]): string[] {
  const byName = new Map(workspaces.map((ws) => [ws.name, ws]));
  const state = new Map<string, "visiting" | "done">();
  const order: string[] = [];
  const visit = (name: string, path: string[]): void => {
    if (state.get(name) === "done") return;
    if (state.get(name) === "visiting") {
      const cycle = [...path.slice(path.indexOf(name)), name];
      throw new Error(`dependency cycle: ${cycle.join(" -> ")}`);
    }
    state.set(name, "visiting");
    const ws = byName.get(name);
    for (const dep of [...(ws?.dependsOn ?? [])].sort()) {
      if (byName.has(dep)) visit(dep, [...path, name]);
    }
    state.set(name, "done");
    order.push(name);
  };
  for (const name of [...byName.keys()].sort()) visit(name, []);
  return order;
}

export function affected(workspaces: Workspace[], changed: string[], global: string[]): string[] {
  const order = buildOrder(workspaces);
  if (changed.some((file) => global.includes(file))) return order;
  const hit = new Set<string>();
  for (const file of changed) {
    const name = owner(workspaces, file);
    if (name !== null) hit.add(name);
  }
  for (const name of order) {
    const ws = workspaces.find((w) => w.name === name)!;
    if (ws.dependsOn.some((dep) => hit.has(dep))) hit.add(name);
  }
  return order.filter((name) => hit.has(name));
}

export function checkBoundaries(workspaces: Workspace[], rules: BoundaryRule[]): string[] {
  const byName = new Map(workspaces.map((ws) => [ws.name, ws]));
  const problems: string[] = [];
  for (const ws of workspaces) {
    for (const dep of ws.dependsOn) {
      const target = byName.get(dep);
      if (target === undefined) {
        problems.push(`${ws.name} depends on ${dep}, which is not in the workspace`);
        continue;
      }
      for (const rule of rules) {
        if (ws.tags.includes(rule.from) && !target.tags.some((tag) => rule.allow.includes(tag))) {
          problems.push(`${ws.name} (${rule.from}) may not depend on ${dep} (${target.tags.join(", ") || "no tags"})`);
        }
      }
    }
  }
  return problems.sort();
}

export interface Resource {
  id: string;
  type: string;
  props: Record<string, string | number | boolean>;
  dependsOn?: string[];
  protected?: boolean;
}

export const IMMUTABLE: Record<string, string[]> = {
  database: ["engine", "region"],
  bucket: ["name", "region"],
  function: ["runtime"],
  queue: ["fifo"],
};

function order(resources: Resource[]): Resource[] {
  const byId = new Map(resources.map((r) => [r.id, r]));
  const done = new Set<string>();
  const visiting = new Set<string>();
  const out: Resource[] = [];
  const visit = (r: Resource, path: string[]) => {
    if (done.has(r.id)) return;
    if (visiting.has(r.id)) throw new Error(`dependency cycle: ${[...path, r.id].join(" -> ")}`);
    visiting.add(r.id);
    for (const dep of [...(r.dependsOn ?? [])].sort()) {
      const target = byId.get(dep);
      if (target) visit(target, [...path, r.id]);
    }
    visiting.delete(r.id);
    done.add(r.id);
    out.push(r);
  };
  for (const r of [...resources].sort((a, b) => a.id.localeCompare(b.id))) visit(r, []);
  return out;
}

function changes(before: Resource["props"], after: Resource["props"]): string[] {
  const keys = [...new Set([...Object.keys(before), ...Object.keys(after)])].sort();
  return keys.filter((k) => before[k] !== after[k]);
}

function describe(before: Resource["props"], after: Resource["props"], keys: string[]): string {
  return keys.map((k) => `${k}: ${String(before[k] ?? "(none)")} -> ${String(after[k] ?? "(none)")}`).join(", ");
}

export function plan(desired: Resource[], actual: Resource[]): string[] {
  const now = new Map(actual.map((r) => [r.id, r]));
  const wanted = new Set(desired.map((r) => r.id));
  for (const r of desired) {
    for (const dep of r.dependsOn ?? []) {
      if (!wanted.has(dep)) throw new Error(`${r.id} depends on unknown ${dep}`);
    }
  }
  const lines: string[] = [];
  for (const r of order(desired)) {
    const current = now.get(r.id);
    if (!current) {
      lines.push(`+ create ${r.id}`);
      continue;
    }
    if (current.type !== r.type) {
      lines.push(`-/+ replace ${r.id} (type: ${current.type} -> ${r.type})`);
      continue;
    }
    const changed = changes(current.props, r.props);
    if (changed.length === 0) continue;
    const immutable = changed.filter((k) => (IMMUTABLE[r.type] ?? []).includes(k));
    if (immutable.length > 0) {
      if (current.protected) throw new Error(`${r.id} is protected and would be replaced`);
      lines.push(`-/+ replace ${r.id} (${describe(current.props, r.props, immutable)})`);
    } else {
      lines.push(`~ update ${r.id} (${describe(current.props, r.props, changed)})`);
    }
  }
  const doomed = order(actual.filter((r) => !wanted.has(r.id))).reverse();
  for (const r of doomed) {
    if (r.protected) throw new Error(`${r.id} is protected and would be deleted`);
    lines.push(`- delete ${r.id}`);
  }
  return lines;
}

export interface FlagRule {
  attribute: string;
  in: string[];
  variant: string;
}

export interface Flag {
  key: string;
  enabled: boolean;
  off: string;
  rules: FlagRule[];
  rollout: Record<string, number>;
  updatedAt: string;
}

export function fnv1a(text: string): number {
  let hash = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    hash ^= text.charCodeAt(i);
    hash = Math.imul(hash, 0x01000193) >>> 0;
  }
  return hash;
}

export function evaluate(flag: Flag, user: { id: string } & Record<string, string>): string {
  if (!flag.enabled) return flag.off;
  for (const rule of flag.rules) {
    const value = user[rule.attribute];
    if (value !== undefined && rule.in.includes(value)) return rule.variant;
  }
  const bucket = fnv1a(`${flag.key}:${user.id}`) % 100;
  let edge = 0;
  for (const [variant, percent] of Object.entries(flag.rollout)) {
    edge += percent;
    if (bucket < edge) return variant;
  }
  return flag.off;
}

export function validateFlag(flag: Flag): string[] {
  const problems: string[] = [];
  const total = Object.values(flag.rollout).reduce((a, b) => a + b, 0);
  if (total > 100) problems.push(`${flag.key}: rollout adds up to ${total}%`);
  if (Object.values(flag.rollout).some((p) => p < 0 || !Number.isInteger(p))) problems.push(`${flag.key}: percentages are whole and positive`);
  return problems;
}

export function staleFlags(flags: Flag[], today: string, days: number): string[] {
  const limit = Date.parse(today) - days * 86_400_000;
  const out: string[] = [];
  for (const flag of [...flags].sort((a, b) => a.key.localeCompare(b.key))) {
    if (Date.parse(flag.updatedAt) > limit) continue;
    const full = Object.entries(flag.rollout).find(([, p]) => p === 100);
    if (!flag.enabled) out.push(`${flag.key}: off since ${flag.updatedAt}, remove the flag and its code`);
    else if (full && flag.rules.length === 0) out.push(`${flag.key}: ${full[0]} for everyone since ${flag.updatedAt}, make it the code`);
  }
  return out;
}

export interface Sample {
  requests: number;
  errors: number;
  p99: number;
}

export interface CanaryPolicy {
  steps: number[];
  minRequests: number;
  maxErrorRateIncrease: number;
  maxLatencyRatio: number;
}

export type Decision =
  | { action: "promote"; to: number }
  | { action: "wait"; reason: string }
  | { action: "rollback"; reason: string }
  | { action: "done" };

export function analyse(policy: CanaryPolicy, weight: number, baseline: Sample, canary: Sample): Decision {
  const index = policy.steps.indexOf(weight);
  if (index < 0) throw new Error(`${weight}% is not a step`);
  if (canary.requests < policy.minRequests) {
    return { action: "wait", reason: `${canary.requests} of ${policy.minRequests} requests` };
  }
  const baseRate = baseline.requests === 0 ? 0 : baseline.errors / baseline.requests;
  const canaryRate = canary.errors / canary.requests;
  const pct = (n: number) => `${(Math.round(n * 10000) / 100).toFixed(2)}%`;
  if (canaryRate - baseRate > policy.maxErrorRateIncrease) {
    return { action: "rollback", reason: `error rate ${pct(canaryRate)} vs ${pct(baseRate)}` };
  }
  if (baseline.p99 > 0 && canary.p99 / baseline.p99 > policy.maxLatencyRatio) {
    return { action: "rollback", reason: `p99 ${canary.p99} ms vs ${baseline.p99} ms` };
  }
  const next = policy.steps[index + 1];
  return next === undefined ? { action: "done" } : { action: "promote", to: next };
}

export function rollout(policy: CanaryPolicy, observe: (weight: number) => { baseline: Sample; canary: Sample }, maxChecks = 100): string[] {
  const log: string[] = [];
  let weight = policy.steps[0]!;
  for (let check = 0; check < maxChecks; check++) {
    const { baseline, canary } = observe(weight);
    const decision = analyse(policy, weight, baseline, canary);
    switch (decision.action) {
      case "wait":
        log.push(`${weight}%: wait (${decision.reason})`);
        break;
      case "promote":
        log.push(`${weight}%: promote to ${decision.to}%`);
        weight = decision.to;
        break;
      case "rollback":
        log.push(`${weight}%: rollback (${decision.reason})`);
        return log;
      case "done":
        log.push(`${weight}%: done`);
        return log;
    }
  }
  log.push(`${weight}%: gave up after ${maxChecks} checks`);
  return log;
}
