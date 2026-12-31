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

function find(files: Files, name: string): BuiltFile {
  const file = files[name];
  if (file === undefined) {
    throw new Error(`unknown file: ${name}`);
  }
  return file;
}

export function firstLoad(files: Files, page: string): string[] {
  const loaded = new Set([page]);
  // A Set also visits what is added on the way.
  for (const name of loaded) {
    for (const imported of find(files, name).imports) {
      loaded.add(imported);
    }
  }
  return [...loaded].sort();
}

function sum(files: Files, names: string[]): number {
  return names.reduce((total, name) => total + find(files, name).bytes, 0);
}

export function check(files: Files, budgets: Record<string, number>): Result[] {
  return Object.entries(budgets).map(([page, budget]) => {
    const names = firstLoad(files, page);
    const bytes = sum(files, names);
    // The names are sorted already, and sort keeps the order of equal elements.
    const largest = names.toSorted((a, b) => find(files, b).bytes - find(files, a).bytes).slice(0, 3);
    return { page, bytes, budget, ok: bytes <= budget, largest };
  });
}

function kB(bytes: number): string {
  return `${(bytes / 1000).toFixed(1)} kB`;
}

export function compare(before: Files, after: Files, page: string): string {
  const old = page in before ? firstLoad(before, page) : [];
  const now = firstLoad(after, page);
  const from = sum(before, old);
  const to = sum(after, now);
  if (from === to) {
    return `${page}: ${kB(to)}, no change`;
  }
  const sign = to > from ? "+" : "-";
  const percent = from === 0 ? 100 : Math.round((Math.abs(to - from) / from) * 100);
  const parts = [`${page}: ${kB(from)} → ${kB(to)} (${sign}${kB(Math.abs(to - from))}, ${sign}${percent}%)`];
  const added = now.filter((name) => !old.includes(name));
  const gone = old.filter((name) => !now.includes(name));
  if (added.length > 0) {
    parts.push(`new: ${added.join(", ")}`);
  }
  if (gone.length > 0) {
    parts.push(`gone: ${gone.join(", ")}`);
  }
  return parts.join(", ");
}
