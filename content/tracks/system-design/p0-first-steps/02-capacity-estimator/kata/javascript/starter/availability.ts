// Availability of compositions. Availabilities are fractions: 0.999 means 99.9 %.

/** All parts are needed: the availabilities multiply. */
export function serial(...parts: number[]): number {
  throw new Error("todo serial");
}

/** Any one of the independent copies is enough. */
export function parallel(each: number, copies: number): number {
  throw new Error("todo parallel");
}

/** Seconds of downtime in a 365-day year, rounded to whole seconds. */
export function downtimePerYear(availability: number): number {
  throw new Error("todo downtime");
}
