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

export function check(need: Need, value: unknown): string[] {
  throw new Error("todo check");
}

export function canRelease(contracts: Contract[], answers: Record<string, unknown>): Verdict {
  throw new Error("todo canRelease");
}
