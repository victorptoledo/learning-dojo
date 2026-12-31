// Tickets of a help desk.

import { HOURS, type Priority } from "./priority.ts";

export type Ticket = { id: string; priority: Priority; waitedHours: number };
export type CloseReport = { closed: string[]; failed: { id: string; reason: string }[] };

/** Whether the ticket waited longer than its priority allows. */
export function isLate(ticket: Ticket): boolean {
  return ticket.waitedHours > HOURS[ticket.priority];
}

/** How many tickets each priority has. */
export function countByPriority(tickets: readonly Ticket[]): Record<Priority, number> {
  const counts: Record<Priority, number> = { low: 0, normal: 0, urgent: 0 };
  for (const { priority } of tickets) {
    counts[priority]++;
  }
  return counts;
}

/** Closes every ticket at the same time and reports what failed. */
export async function closeAll(
  ids: readonly string[],
  close: (id: string) => Promise<void>,
): Promise<CloseReport> {
  const report: CloseReport = { closed: [], failed: [] };
  // The async wrapper turns an error thrown before the promise into a rejection.
  const results = await Promise.allSettled(ids.map(async (id) => close(id)));
  for (const [index, id] of ids.entries()) {
    const result = results[index];
    if (result?.status === "rejected") {
      const reason = result.reason instanceof Error ? result.reason.message : String(result.reason);
      report.failed.push({ id, reason });
    } else {
      report.closed.push(id);
    }
  }
  return report;
}
