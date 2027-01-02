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
  return runToCompletion(jobs, (a, b) => a.arrival - b.arrival);
}

/** Non-preemptive shortest job first; ties by arrival, then input order. */
export function sjf(jobs: readonly Job[]): Slice[] {
  return runToCompletion(jobs, (a, b) => a.burst - b.burst || a.arrival - b.arrival);
}

/** Preemptive shortest remaining time first; ties by arrival, then input order. */
export function srtf(jobs: readonly Job[]): Slice[] {
  check(jobs);
  let pending = jobs.map((job) => ({ ...job, left: job.burst }));
  const timeline: Slice[] = [];
  let t = 0;
  while (pending.length > 0) {
    const nextArrival = Math.min(...pending.map((job) => job.arrival).filter((arrival) => arrival > t));
    // sort is stable, so equal jobs keep the input order
    const [job] = pending
      .filter((candidate) => candidate.arrival <= t)
      .sort((a, b) => a.left - b.left || a.arrival - b.arrival);
    if (!job) {
      t = nextArrival;
      continue;
    }
    // run until it finishes or until somebody arrives: nothing can change before
    const until = Math.min(t + job.left, nextArrival);
    add(timeline, job.name, t, until); // your append-and-merge helper
    job.left -= until - t;
    pending = pending.filter((candidate) => candidate.left > 0);
    t = until;
  }
  return timeline;
}

/** Round robin with a time quantum and a cost for switching between different jobs. */
export function roundRobin(jobs: readonly Job[], quantum: number, switchCost = 0): Slice[] {
  check(jobs);
  if (quantum <= 0 || switchCost < 0) {
    throw new RangeError("the quantum must be positive and the switch cost not negative");
  }
  const arriving = jobs.toSorted((a, b) => a.arrival - b.arrival).map((job) => ({ ...job, left: job.burst }));
  const queue: typeof arriving = [];
  const timeline: Slice[] = [];
  let t = 0;
  let last: string | undefined;
  const admit = () => {
    while (arriving[0] && arriving[0].arrival <= t) queue.push(arriving.shift()!);
  };
  admit();
  while (queue.length > 0 || arriving.length > 0) {
    const job = queue.shift();
    if (!job) {
      t = arriving[0]!.arrival;
      last = undefined; // the CPU was idle
      admit();
      continue;
    }
    if (last !== undefined && last !== job.name) {
      t += switchCost;
      admit();
    }
    const run = Math.min(quantum, job.left);
    add(timeline, job.name, t, t + run);
    t += run;
    job.left -= run;
    admit();
    if (job.left > 0) queue.push(job);
    last = job.name;
  }
  return timeline;
}

/** Turnaround, waiting and response time of every job in a timeline. */
export function metrics(jobs: readonly Job[], timeline: readonly Slice[]): Metrics {
  const result: Metrics = { turnaround: new Map(), waiting: new Map(), response: new Map() };
  for (const { name, arrival, burst } of jobs) {
    const slices = timeline.filter((slice) => slice.name === name);
    if (slices.reduce((sum, slice) => sum + slice.end - slice.start, 0) !== burst) {
      throw new RangeError(`the timeline does not run ${name} for its whole burst`);
    }
    const turnaround = Math.max(...slices.map((slice) => slice.end)) - arrival;
    result.turnaround.set(name, turnaround);
    result.waiting.set(name, turnaround - burst);
    result.response.set(name, Math.min(...slices.map((slice) => slice.start)) - arrival);
  }
  return result;
}

/** Whenever the CPU is free, the first ready job in the given order runs to completion. */
function runToCompletion(jobs: readonly Job[], order: (a: Job, b: Job) => number): Slice[] {
  check(jobs);
  const pending = jobs.toSorted(order);
  const timeline: Slice[] = [];
  let t = 0;
  while (pending.length > 0) {
    t = Math.max(t, Math.min(...pending.map((job) => job.arrival)));
    const [job] = pending.splice(pending.findIndex((candidate) => candidate.arrival <= t), 1);
    add(timeline, job!.name, t, t + job!.burst);
    t += job!.burst;
  }
  return timeline;
}

/** Appends a slice, merging it with the previous one when the same job just continues. */
function add(timeline: Slice[], name: string, start: number, end: number): void {
  const last = timeline.at(-1);
  if (last?.name === name && last.end === start) last.end = end;
  else timeline.push({ name, start, end });
}

function check(jobs: readonly Job[]): void {
  if (jobs.length === 0) throw new RangeError("no jobs");
  if (new Set(jobs.map((job) => job.name)).size < jobs.length) throw new RangeError("job names must be unique");
  const invalid = jobs.find((job) => job.arrival < 0 || job.burst <= 0);
  if (invalid) throw new RangeError(`invalid job ${invalid.name}`);
}
