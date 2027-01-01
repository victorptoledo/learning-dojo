// Back-of-the-envelope capacity arithmetic. Every count is rounded up.

/** Average requests per second over a 86,400-second day. */
export function requestsPerSecond(dailyUsers: number, requestsPerUserPerDay: number): number {
  throw new Error("todo requests per second");
}

/** The peak load: average × factor (factor at least 1). */
export function peak(average: number, factor: number): number {
  throw new Error("todo peak");
}

/** Total bytes stored over the days, every replica counted. */
export function storageBytes(itemsPerDay: number, bytesPerItem: number, days: number, replicas: number): number {
  throw new Error("todo storage");
}

/** Servers so that none runs above the utilization at peak, plus one spare. */
export function serversNeeded(peakRps: number, rpsPerServer: number, maxUtilizationPercent: number): number {
  throw new Error("todo servers");
}

/** Little's law: requests in flight = throughput × latency. */
export function inFlight(rps: number, latencyMs: number): number {
  throw new Error("todo in flight");
}
