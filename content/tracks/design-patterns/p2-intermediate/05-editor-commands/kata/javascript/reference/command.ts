import type { Document } from "./document.ts";

/**
 * An edit as an object: it can be run, undone after running, and described. A command that
 * throws from `execute` must leave the document unchanged.
 */
export interface Command {
  execute(document: Document): void;
  undo(document: Document): void;
  describe(): string;
}
