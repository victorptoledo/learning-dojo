// The commands the robot understands.

import { z } from "zod";

/** todo: a discriminated union on "type" with move, turn and say. */
export const CommandSchema = z.object({ type: z.string() });

export type Command = z.infer<typeof CommandSchema>;
export type CommandType = Command["type"];
export type CommandOf<T extends CommandType> = Extract<Command, { type: T }>;
