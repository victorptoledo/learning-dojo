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

export function loadConfig(spec: Record<string, FieldSpec>, env: Record<string, string | undefined>): Config {
  throw new Error(`todo: load ${Object.keys(spec).length} settings from ${Object.keys(env).length} variables`);
}

export function describeConfig(spec: Record<string, FieldSpec>, config: Config): string[] {
  throw new Error(`todo: describe ${Object.keys(config).length} of ${Object.keys(spec).length} settings`);
}

export type CheckResult = "ok" | "timeout" | `failed: ${string}`;

export interface Readiness {
  ready: boolean;
  checks: Record<string, CheckResult>;
}

export async function checkReadiness(checks: Record<string, () => Promise<void>>, timeoutMs: number): Promise<Readiness> {
  throw new Error(`todo: run ${Object.keys(checks).length} checks within ${timeoutMs} ms`);
}
