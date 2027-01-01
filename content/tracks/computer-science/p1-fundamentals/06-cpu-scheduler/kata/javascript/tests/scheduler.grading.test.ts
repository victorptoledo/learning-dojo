import assert from "node:assert/strict";
import { test } from "node:test";
import { average, fcfs, metrics, roundRobin, sjf, srtf, type Job, type Slice } from "../scheduler.ts";
import { seeded } from "./random.ts";

/** "A 0 8, B 1 4" is job A (arrival 0, burst 8) and job B (arrival 1, burst 4). */
const jobsOf = (text: string): Job[] =>
  text.split(", ").map((part) => {
    const [name, arrival, burst] = part.split(" ");
    return { name: name!, arrival: Number(arrival), burst: Number(burst) };
  });

/** A timeline in the same notation: name, start and end of each slice. */
const show = (timeline: Slice[]) => timeline.map((s) => `${s.name} ${s.start} ${s.end}`).join(", ");

const JOBS = jobsOf("A 0 8, B 1 4, C 2 9, D 3 5");

test("fcfs: the example", () => {
  assert.equal(show(fcfs(JOBS)), "A 0 8, B 8 12, C 12 21, D 21 26");
});

test("fcfs sorts by arrival and keeps the input order on ties", () => {
  assert.equal(show(fcfs(jobsOf("late 5 1, x 0 2, y 0 2"))), "x 0 2, y 2 4, late 5 6");
});

test("sjf: the example", () => {
  assert.equal(show(sjf(JOBS)), "A 0 8, B 8 12, D 12 17, C 17 26");
});

test("sjf breaks ties by arrival, then by input order", () => {
  assert.equal(show(sjf(jobsOf("long 0 10, p 3 2, q 1 2, r 1 2"))), "long 0 10, q 10 12, r 12 14, p 14 16");
});

test("srtf preempts when a shorter job arrives", () => {
  assert.equal(show(srtf(JOBS)), "A 0 1, B 1 5, D 5 10, A 10 17, C 17 26");
});

test("srtf does not preempt for an equal remaining time", () => {
  assert.equal(show(srtf(jobsOf("a 0 4, b 2 2"))), "a 0 4, b 4 6");
});

test("roundRobin: the example", () => {
  assert.equal(
    show(roundRobin(JOBS, 3)),
    "A 0 3, B 3 6, C 6 9, D 9 12, A 12 15, B 15 16, C 16 19, D 19 21, A 21 23, C 23 26",
  );
});

test("roundRobin queues new arrivals before the preempted job", () => {
  // b arrives exactly when a's quantum ends, so it runs before a continues
  assert.equal(show(roundRobin(jobsOf("a 0 4, b 2 2"), 2)), "a 0 2, b 2 4, a 4 6");
});

test("roundRobin merges a job that keeps the CPU", () => {
  assert.equal(show(roundRobin(jobsOf("solo 0 7"), 3)), "solo 0 7");
  assert.equal(show(roundRobin(jobsOf("a 0 2, b 0 6"), 2)), "a 0 2, b 2 8");
});

test("roundRobin charges switches between different jobs", () => {
  assert.equal(show(roundRobin(jobsOf("A 0 5, B 0 3"), 2, 1)), "A 0 2, B 3 5, A 6 8, B 9 10, A 11 12");
});

test("roundRobin has no switch cost after idle time", () => {
  assert.equal(show(roundRobin(jobsOf("a 0 2, b 10 3"), 5, 2)), "a 0 2, b 10 13");
});

test("roundRobin: arrivals during a switch join the queue", () => {
  // a 0-2, switch 2-3 (c arrives at 3, after b was chosen), b 3-5, switch, c 6-7
  assert.equal(show(roundRobin(jobsOf("a 0 2, b 0 2, c 3 1"), 2, 1)), "a 0 2, b 3 5, c 6 7");
});

test("every policy handles idle gaps", () => {
  const jobs = jobsOf("a 2 1, b 9 2");
  for (const timeline of [fcfs(jobs), sjf(jobs), srtf(jobs), roundRobin(jobs, 4)]) {
    assert.equal(show(timeline), "a 2 3, b 9 11");
  }
});

test("the metrics of the example", () => {
  const m = metrics(JOBS, roundRobin(JOBS, 3));
  assert.deepEqual(m.turnaround, new Map([["A", 23], ["B", 15], ["C", 24], ["D", 18]]));
  assert.deepEqual(m.waiting, new Map([["A", 15], ["B", 11], ["C", 15], ["D", 13]]));
  assert.deepEqual(m.response, new Map([["A", 0], ["B", 2], ["C", 4], ["D", 6]]));
  const shortest = metrics(JOBS, sjf(JOBS));
  assert.deepEqual([average(shortest.turnaround), average(shortest.waiting)], [14.25, 7.75]);
});

test("metrics rejects a timeline that does not finish a job", () => {
  assert.throws(() => metrics(JOBS, [{ name: "A", start: 0, end: 8 }]), RangeError);
});

test("invalid input is rejected", () => {
  for (const jobs of [[], jobsOf("a 0 0"), jobsOf("a -1 2"), jobsOf("a 0 1, a 1 1")]) {
    for (const policy of [fcfs, sjf, srtf, (list: Job[]) => roundRobin(list, 2)]) {
      assert.throws(() => policy(jobs), RangeError, JSON.stringify(jobs));
    }
  }
  assert.throws(() => roundRobin(JOBS, 0), RangeError);
  assert.throws(() => roundRobin(JOBS, -1), RangeError);
  assert.throws(() => roundRobin(JOBS, 2, -1), RangeError);
});

test("the policies do not change their input", () => {
  const jobs = jobsOf("late 5 1, x 0 2, y 0 2");
  for (const policy of [fcfs, sjf, srtf, (list: Job[]) => roundRobin(list, 1)]) policy(jobs);
  assert.deepEqual(jobs, jobsOf("late 5 1, x 0 2, y 0 2"));
});

const randomJobs = (random: (n: number) => number): Job[] =>
  Array.from({ length: 1 + random(9) }, (_, i) => ({ name: `j${i}`, arrival: random(31), burst: 1 + random(12) }));

const waiting = (jobs: Job[], timeline: Slice[]) => average(metrics(jobs, timeline).waiting);

test("random workloads give valid timelines", () => {
  const random = seeded(5);
  for (let round = 0; round < 300; round++) {
    const jobs = randomJobs(random);
    for (const timeline of [fcfs(jobs), sjf(jobs), srtf(jobs), roundRobin(jobs, 1 + random(6), random(3))]) {
      for (const [i, slice] of timeline.entries()) {
        const before = timeline[i - 1];
        const arrival = jobs.find((job) => job.name === slice.name)!.arrival;
        assert.ok(slice.start < slice.end && slice.start >= arrival, show([slice]));
        if (!before) continue;
        assert.ok(before.end <= slice.start, `overlap: ${show([before, slice])}`);
        assert.ok(before.name !== slice.name || before.end < slice.start, `unmerged: ${show([before, slice])}`);
      }
      metrics(jobs, timeline); // every job ran exactly its burst
    }
  }
});

test("srtf has the lowest average waiting time", () => {
  const random = seeded(6);
  for (let round = 0; round < 300; round++) {
    const jobs = randomJobs(random);
    const best = waiting(jobs, srtf(jobs)) - 1e-9;
    for (const timeline of [fcfs(jobs), sjf(jobs), roundRobin(jobs, 2)]) {
      assert.ok(best <= waiting(jobs, timeline), JSON.stringify(jobs));
    }
  }
});

test("sjf beats fcfs when everyone arrives together", () => {
  const random = seeded(9);
  for (let round = 0; round < 200; round++) {
    const jobs = randomJobs(random).map((job) => ({ ...job, arrival: 0 }));
    assert.ok(waiting(jobs, sjf(jobs)) <= waiting(jobs, fcfs(jobs)) + 1e-9, JSON.stringify(jobs));
  }
});
