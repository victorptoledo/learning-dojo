export interface Io {
  stdout(line: string): void;
  stderr(line: string): void;
}

export const USAGE = "usage: tip [--percent N] <amount>";

export function tip(amount: number, percent: number): { tip: number; total: number } {
  throw new Error("todo: write tip()");
}

export function main(argv: string[], io: Io): number {
  throw new Error("todo: write main()");
}
