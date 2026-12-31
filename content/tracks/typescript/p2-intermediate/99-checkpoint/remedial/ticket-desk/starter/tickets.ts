// Tickets of a help desk.

import type { Priority } from "./priority.ts";

export type Ticket = { id: string; priority: Priority; waitedHours: number };
export type CloseReport = { closed: string[]; failed: { id: string; reason: string }[] };

/** Whether the ticket waited longer than its priority allows. */
export function isLate(ticket: Ticket): boolean {
  throw new Error("todo: write isLate()");
}

/** How many tickets each priority has. */
export function countByPriority(tickets: readonly Ticket[]): Record<Priority, number> {
  throw new Error("todo: write countByPriority()");
}

/** Closes every ticket at the same time and reports what failed. */
export async function closeAll(
  ids: readonly string[],
  close: (id: string) => Promise<void>,
): Promise<CloseReport> {
  throw new Error("todo: write closeAll()");
}
