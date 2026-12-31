// Runs a message on the robot.

import type { Command } from "./commands.ts";

/** todo: one handler per command type, each with its own command. */
export type Handlers = Record<string, (command: any) => string>;

export type RunResult =
  | { status: "done"; reply: string }
  | { status: "rejected"; reason: "checksum" | "json" | "schema" };

/** Checks a message and calls the handler for its command. */
export function run(message: string, handlers: Handlers): RunResult {
  throw new Error("todo: write run()");
}

/** Calls the handler of the command's type. */
export function dispatch(command: Command, handlers: Handlers): string {
  throw new Error("todo: write dispatch()");
}
