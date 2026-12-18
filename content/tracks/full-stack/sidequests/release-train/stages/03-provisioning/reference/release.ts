// A release train: contracts, safe migrations, infrastructure plans, feature flags and canaries.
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

export type Step =
  | { op: "addColumn"; column: string; notNull?: boolean; hasDefault?: boolean }
  | { op: "dropColumn"; column: string }
  | { op: "renameColumn"; column: string; to: string };

export interface Release {
  version: string;
  steps: Step[];
  reads: string[];
  inserts: string[];
}

function tableOf(column: string): string {
  return column.slice(0, column.indexOf("."));
}

export function checkMigrations(initial: string[], releases: Release[]): string[] {
  const schema = new Set(initial);
  const problems: string[] = [];
  let previous: Release | null = null;
  for (const release of releases) {
    for (const step of release.steps) {
      const used = (column: string) => previous !== null && previous.reads.includes(column);
      if (step.op === "addColumn") {
        if (schema.has(step.column)) problems.push(`${release.version}: ${step.column} already exists`);
        if (step.notNull && !step.hasDefault && previous?.inserts.includes(tableOf(step.column))) {
          problems.push(`${release.version}: adds ${step.column} NOT NULL without a default while ${previous.version} inserts into ${tableOf(step.column)}`);
        }
        schema.add(step.column);
      } else {
        if (!schema.has(step.column)) {
          problems.push(`${release.version}: ${step.column} does not exist`);
          continue;
        }
        if (used(step.column)) {
          const verb = step.op === "dropColumn" ? "drops" : "renames";
          problems.push(`${release.version}: ${verb} ${step.column} while ${previous!.version} still reads it`);
        }
        schema.delete(step.column);
        if (step.op === "renameColumn") schema.add(step.to);
      }
    }
    for (const column of release.reads) {
      if (!schema.has(column)) problems.push(`${release.version}: reads ${column}, which does not exist`);
    }
    previous = release;
  }
  return problems;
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
