export type Need = "string" | "number" | "boolean" | "any" | { list: Need } | { maybe: Need } | { fields: Record<string, Need> };

export interface Contract {
  reader: string;
  endpoint: string;
  need: Need;
  live: boolean;
}

export interface Verdict {
  ok: boolean;
  blocked: string[];
  warnings: string[];
}

function typeName(value: unknown): string {
  return value === null ? "null" : Array.isArray(value) ? "list" : typeof value;
}

function isObject(value: unknown): value is Record<string, unknown> {
  return typeName(value) === "object";
}

function checkAt(path: string, need: Need, value: unknown): string[] {
  if (typeof need === "object" && "maybe" in need) {
    return value === undefined || value === null ? [] : checkAt(path, need.maybe, value);
  }
  const place = path === "" ? "(root)" : path;
  if (value === undefined) {
    return [`${place}: missing`];
  }
  const wrong = (expected: string) => [`${place}: expected ${expected}, got ${typeName(value)}`];
  if (typeof need === "string") {
    return need === "any" || typeName(value) === need ? [] : wrong(need);
  }
  if ("list" in need) {
    return Array.isArray(value) ? value.flatMap((element, i) => checkAt(`${path}[${i}]`, need.list, element)) : wrong("list");
  }
  if (!isObject(value)) {
    return wrong("object");
  }
  return Object.entries(need.fields).flatMap(([name, inner]) =>
    checkAt(path === "" ? name : `${path}.${name}`, inner, Object.hasOwn(value, name) ? value[name] : undefined),
  );
}

export function check(need: Need, value: unknown): string[] {
  return checkAt("", need, value);
}

export function canRelease(contracts: Contract[], answers: Record<string, unknown>): Verdict {
  const blocked: string[] = [];
  const warnings: string[] = [];
  for (const { reader, endpoint, need, live } of contracts) {
    const problems = Object.hasOwn(answers, endpoint) ? check(need, answers[endpoint]) : ["no such endpoint"];
    (live ? blocked : warnings).push(...problems.map((problem) => `${reader} ${endpoint}: ${problem}`));
  }
  return { ok: blocked.length === 0, blocked, warnings };
}
