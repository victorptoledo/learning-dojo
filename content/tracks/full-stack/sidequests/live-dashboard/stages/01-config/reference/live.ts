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
