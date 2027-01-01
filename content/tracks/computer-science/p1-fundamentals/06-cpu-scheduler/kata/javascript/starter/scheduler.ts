/** CPU scheduling policies on one core, and the metrics that compare them. */

/** A job: when it arrives and how much CPU time it needs. */
export interface Job {
  name: string;
  arrival: number;
  burst: number;
}

/** A stretch of time during which one job ran. */
export interface Slice {
  name: string;
  start: number;
  end: number;
}

/** What every job experienced, by job name. */
export interface Metrics {
  turnaround: Map<string, number>;
  waiting: Map<string, number>;
  response: Map<string, number>;
}

export const average = (times: ReadonlyMap<string, number>): number =>
  [...times.values()].reduce((sum, time) => sum + time, 0) / times.size;

/** First come, first served: arrival order, each job to completion. */
export function fcfs(jobs: readonly Job[]): Slice[] {
  throw new Error("todo write fcfs()");
}

/** Non-preemptive shortest job first; ties by arrival, then input order. */
export function sjf(jobs: readonly Job[]): Slice[] {
  throw new Error("todo write sjf()");
}

/** Preemptive shortest remaining time first; ties by arrival, then input order. */
export function srtf(jobs: readonly Job[]): Slice[] {
  throw new Error("todo write srtf()");
}

/** Round robin with a time quantum and a cost for switching between different jobs. */
export function roundRobin(jobs: readonly Job[], quantum: number, switchCost = 0): Slice[] {
  throw new Error("todo write roundRobin()");
}

/** Turnaround, waiting and response time of every job in a timeline. */
export function metrics(jobs: readonly Job[], timeline: readonly Slice[]): Metrics {
  throw new Error("todo write metrics()");
}
