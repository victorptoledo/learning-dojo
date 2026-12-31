// The commands the robot understands.

import { z } from "zod";

export const CommandSchema = z.discriminatedUnion("type", [
  z.object({ type: z.literal("move"), metres: z.number().refine((metres) => metres !== 0) }),
  z.object({ type: z.literal("turn"), direction: z.enum(["left", "right"]) }),
  z.object({ type: z.literal("say"), text: z.string().min(1) }),
]);

export type Command = z.infer<typeof CommandSchema>;
export type CommandType = Command["type"];
export type CommandOf<T extends CommandType> = Extract<Command, { type: T }>;
