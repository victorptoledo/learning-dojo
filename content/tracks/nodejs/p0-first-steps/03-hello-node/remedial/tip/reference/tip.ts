import { parseArgs } from "node:util";

export interface Io {
  stdout(line: string): void;
  stderr(line: string): void;
}

export const USAGE = "usage: tip [--percent N] <amount>";

const cents = (value: number): number => Math.round(value * 100) / 100;

export function tip(amount: number, percent: number): { tip: number; total: number } {
  const extra = cents((amount * percent) / 100);
  return { tip: extra, total: cents(amount + extra) };
}

function parse(argv: string[]) {
  try {
    return parseArgs({
      args: argv,
      options: { percent: { type: "string", short: "p", default: "10" } },
      allowPositionals: true,
    });
  } catch {
    return null;
  }
}

export function main(argv: string[], io: Io): number {
  const parsed = parse(argv);
  const [text] = parsed?.positionals ?? [];
  if (!parsed || text === undefined || parsed.positionals.length > 1) {
    io.stderr(USAGE);
    return 2;
  }
  const amount = Number(text);
  if (!(amount > 0 && Number.isFinite(amount))) {
    io.stderr(`error: not an amount: ${text}`);
    return 2;
  }
  const percent = Number(parsed.values.percent);
  if (parsed.values.percent.trim() === "" || !(percent >= 0 && percent <= 100)) {
    io.stderr(`error: not a percent: ${parsed.values.percent}`);
    return 2;
  }
  const result = tip(amount, percent);
  io.stdout(`tip ${result.tip.toFixed(2)}, total ${result.total.toFixed(2)}`);
  return 0;
}
