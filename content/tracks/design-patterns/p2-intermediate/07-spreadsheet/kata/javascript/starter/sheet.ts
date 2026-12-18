import type { Style } from "./style.ts";

/** todo: what a Sheet needs to come back to this moment, readable only by the Sheet. */
export class Snapshot {}

export class Sheet {
  /** Sets a cell to a number, a formula starting with '=', or "" to clear it, and returns the cells whose value changed. */
  set(name: string, input: string): string[] {
    throw new Error(`todo: set ${name} to ${input}`);
  }

  value(name: string): number {
    throw new Error(`todo: ${name}`);
  }

  input(name: string): string {
    throw new Error(`todo: ${name}`);
  }

  save(): Snapshot {
    throw new Error("todo");
  }

  restore(snapshot: Snapshot): void {
    throw new Error(`todo: ${String(snapshot)}`);
  }

  style(name: string, bold: boolean, color: string): void {
    throw new Error(`todo: ${name} ${bold} ${color}`);
  }

  styleOf(name: string): Style {
    throw new Error(`todo: ${name}`);
  }

  distinctStyles(): number {
    throw new Error("todo");
  }
}
