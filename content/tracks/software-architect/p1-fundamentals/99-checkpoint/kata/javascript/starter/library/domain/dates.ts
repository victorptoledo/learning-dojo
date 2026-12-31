/** A calendar date such as "2026-03-01". ISO dates sort and compare correctly as strings. */
export type IsoDate = string;

/** Answers what day it is. */
export type Today = () => IsoDate;

const DAY = 86_400_000;

export function addDays(date: IsoDate, days: number): IsoDate {
  return new Date(Date.parse(date) + days * DAY).toISOString().slice(0, 10);
}

/** Whole days from the first date to the second; negative when the second is earlier. */
export function daysBetween(from: IsoDate, to: IsoDate): number {
  return (Date.parse(to) - Date.parse(from)) / DAY;
}
