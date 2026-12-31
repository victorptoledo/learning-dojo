/** Counts how often the expensive parts run. Do not change this file. */
export const counts = { chart: 0, total: 0 };

export function count(part: keyof typeof counts): void {
  counts[part] += 1;
}

export function resetCounts(): void {
  counts.chart = 0;
  counts.total = 0;
}
