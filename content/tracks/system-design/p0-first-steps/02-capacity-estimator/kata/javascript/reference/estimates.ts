// Back-of-the-envelope capacity arithmetic. Every count is rounded up.

const SECONDS_PER_DAY = 86_400;

/** Average requests per second over a 86,400-second day. */
export function requestsPerSecond(dailyUsers: number, requestsPerUserPerDay: number): number {
  notNegative(dailyUsers, "daily users");
  notNegative(requestsPerUserPerDay, "requests per user");
  return Math.ceil((dailyUsers * requestsPerUserPerDay) / SECONDS_PER_DAY);
}

/** The peak load: average × factor (factor at least 1). */
export function peak(average: number, factor: number): number {
  notNegative(average, "average");
  if (!(factor >= 1)) {
    throw new RangeError("the peak factor must be at least 1");
  }
  return Math.ceil(average * factor);
}

/** Total bytes stored over the days, every replica counted. */
export function storageBytes(itemsPerDay: number, bytesPerItem: number, days: number, replicas: number): number {
  for (const value of [itemsPerDay, bytesPerItem, days, replicas]) {
    notNegative(value, "a count");
  }
  const total = itemsPerDay * bytesPerItem * days * replicas;
  if (total > Number.MAX_SAFE_INTEGER) {
    throw new RangeError("the total is too big to be exact");
  }
  return total;
}

/** Servers so that none runs above the utilization at peak, plus one spare. */
export function serversNeeded(peakRps: number, rpsPerServer: number, maxUtilizationPercent: number): number {
  notNegative(peakRps, "peak");
  if (rpsPerServer < 1) {
    throw new RangeError("a server must handle at least 1 request per second");
  }
  if (maxUtilizationPercent < 1 || maxUtilizationPercent > 100) {
    throw new RangeError("utilization must be between 1 and 100 percent");
  }
  return Math.ceil((peakRps * 100) / (rpsPerServer * maxUtilizationPercent)) + 1;
}

/** Little's law: requests in flight = throughput × latency. */
export function inFlight(rps: number, latencyMs: number): number {
  notNegative(rps, "requests per second");
  notNegative(latencyMs, "latency");
  return Math.ceil((rps * latencyMs) / 1000);
}

function notNegative(value: number, what: string): void {
  if (value < 0) {
    throw new RangeError(`${what} cannot be negative`);
  }
}
