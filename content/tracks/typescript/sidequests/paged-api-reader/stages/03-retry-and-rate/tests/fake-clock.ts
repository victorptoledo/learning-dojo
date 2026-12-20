// A clock that never really waits: sleep moves time forward at once and records the wait.
import type { Clock } from "../crawler.ts";

export interface FakeClock extends Clock {
  sleeps: number[];
  /** When true, sleep waits until its signal aborts instead of moving time. */
  hold: boolean;
}

export function fakeClock(start = 0): FakeClock {
  let time = start;
  const clock: FakeClock = {
    sleeps: [],
    hold: false,
    now: () => time,
    sleep(ms, signal) {
      if (signal?.aborted) return Promise.reject(signal.reason);
      clock.sleeps.push(ms);
      if (!clock.hold) {
        time += ms;
        return Promise.resolve();
      }
      return new Promise((_, reject) => signal?.addEventListener("abort", () => reject(signal.reason), { once: true }));
    },
  };
  return clock;
}
