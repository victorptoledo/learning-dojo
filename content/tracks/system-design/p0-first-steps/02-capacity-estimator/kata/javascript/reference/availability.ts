// Availability of compositions. Availabilities are fractions: 0.999 means 99.9 %.

const SECONDS_PER_YEAR = 365 * 86_400;

/** All parts are needed: the availabilities multiply. */
export function serial(...parts: number[]): number {
  if (parts.length === 0) {
    throw new RangeError("at least one part is needed");
  }
  return parts.reduce((result, part) => result * fraction(part), 1);
}

/** Any one of the independent copies is enough. */
export function parallel(each: number, copies: number): number {
  fraction(each);
  if (copies < 1) {
    throw new RangeError("at least one copy is needed");
  }
  return 1 - (1 - each) ** copies;
}

/** Seconds of downtime in a 365-day year, rounded to whole seconds. */
export function downtimePerYear(availability: number): number {
  return Math.round((1 - fraction(availability)) * SECONDS_PER_YEAR);
}

function fraction(value: number): number {
  if (!(value >= 0 && value <= 1)) {
    throw new RangeError(`an availability is a fraction between 0 and 1: ${value}`);
  }
  return value;
}
