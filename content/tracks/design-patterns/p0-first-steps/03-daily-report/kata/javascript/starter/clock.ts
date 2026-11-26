// A tiny date library for the kata, the role java.time plays in Java. Leave it as it is.

/** The current instant and the time zone in which "today" is read. */
export interface Clock {
  now(): Date;
  readonly timeZone: string;
}

/** The machine's clock, in the machine's time zone. */
export const systemClock: Clock = {
  now: () => new Date(),
  timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone,
};

/** A clock stopped at `instant` (an ISO string), for tests. */
export function fixedClock(instant: string, timeZone: string): Clock {
  return { now: () => new Date(instant), timeZone };
}

/** The calendar day (YYYY-MM-DD) the clock shows in its time zone. */
export function dayOf(clock: Clock): string {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: clock.timeZone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(clock.now());
}

/** `day` moved by `days` calendar days. */
export function addDays(day: string, days: number): string {
  const date = new Date(`${day}T00:00:00Z`);
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}
