/** Given: how a value is written in a report. Whole numbers have no decimals. */
export function formatNumber(value: number): string {
  return Number.isInteger(value) && Math.abs(value) < 1e15 ? String(value + 0) : String(value);
}
