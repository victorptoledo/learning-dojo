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
