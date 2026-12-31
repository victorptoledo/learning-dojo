// Runs a message on the robot.

import { type Command, type CommandOf, CommandSchema, type CommandType } from "./commands.ts";
import { checksum, split } from "./vendor/checksum.js";

export type Handlers = { [T in CommandType]: (command: CommandOf<T>) => string };

export type RunResult =
  | { status: "done"; reply: string }
  | { status: "rejected"; reason: "checksum" | "json" | "schema" };

/** Checks a message and calls the handler for its command. */
export function run(message: string, handlers: Handlers): RunResult {
  const parts = split(message);
  if (parts === null || parts.sum !== checksum(parts.text)) {
    return { status: "rejected", reason: "checksum" };
  }
  let input: unknown;
  try {
    input = JSON.parse(parts.text);
  } catch {
    return { status: "rejected", reason: "json" };
  }
  const parsed = CommandSchema.safeParse(input);
  if (!parsed.success) {
    return { status: "rejected", reason: "schema" };
  }
  return { status: "done", reply: dispatch(parsed.data, handlers) };
}

/** Calls the handler of the command's type. */
export function dispatch(command: Command, handlers: Handlers): string {
  switch (command.type) {
    case "move":
      return handlers.move(command);
    case "turn":
      return handlers.turn(command);
    case "say":
      return handlers.say(command);
  }
}
