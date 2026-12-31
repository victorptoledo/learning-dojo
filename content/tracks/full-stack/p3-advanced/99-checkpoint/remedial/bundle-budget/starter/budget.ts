export interface BuiltFile {
  bytes: number;
  imports: string[];
  lazy: string[];
}

export type Files = Record<string, BuiltFile>;

export interface Result {
  page: string;
  bytes: number;
  budget: number;
  ok: boolean;
  largest: string[];
}

export function firstLoad(files: Files, page: string): string[] {
  throw new Error("todo firstLoad");
}

export function check(files: Files, budgets: Record<string, number>): Result[] {
  throw new Error("todo check");
}

export function compare(before: Files, after: Files, page: string): string {
  throw new Error("todo compare");
}
