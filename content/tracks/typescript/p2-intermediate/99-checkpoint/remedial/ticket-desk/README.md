# Ticket Desk

Practice for *Checkpoint 2*. Two small modules work together.

**`priority.ts`**

1. `Priority` is `string` in the starter. Derive `"low" | "normal" | "urgent"` from the
   `PRIORITIES` list with an indexed access type.
2. `HOURS` says how long each priority may wait: 72, 24 and 2 hours. Write it with
   `as const satisfies Record<Priority, number>`, so a missing priority does not compile and the
   literal types stay.
3. `isPriority(value: unknown)` is a type predicate.

**`tickets.ts`**

| Function | Does |
| --- | --- |
| `isLate(ticket)` | Whether the ticket has waited **longer** than its priority allows |
| `countByPriority(tickets)` | A count per priority, with **every** priority present |
| `closeAll(ids, close)` | Calls `close(id)` for every id at the same time and resolves with `{ closed, failed }`, both in the order of the ids. A rejection puts `{ id, reason }` in `failed`, with the message of an `Error` or `String(value)` of anything else, and never stops the others |

Import from `./priority.ts` with its extension, and use `import type` for what is only a type.

Tools: `(typeof LIST)[number]`, `satisfies`, `Record`, `Promise.allSettled`.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
