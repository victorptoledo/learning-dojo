// A shed full of tools, read from text lines.

export type Tool = { id: string; name: string; copies: number };
export type Result<T> = { ok: true; value: T } | { ok: false; error: string };
export type LineError = { line: number; error: string };

/** The tool written as `id, name, copies`, or what is wrong with the line. */
export function parseTool(line: string): Result<Tool> {
  throw new Error("todo: write parseTool()");
}

/** Items by id. */
export class Registry<T extends { id: string }> {
  add(item: T): void {
    throw new Error("todo: write add()");
  }

  get(id: string): T | undefined {
    throw new Error("todo: write get()");
  }

  get size(): number {
    throw new Error("todo: write size");
  }

  all(): T[] {
    throw new Error("todo: write all()");
  }
}

/** Every valid line in a registry, and the problems of the others. */
export function loadShed(lines: Iterable<string>): {
  shed: Registry<Tool>;
  errors: LineError[];
} {
  throw new Error("todo: write loadShed()");
}
