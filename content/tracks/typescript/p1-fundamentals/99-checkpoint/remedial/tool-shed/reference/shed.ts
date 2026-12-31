// A shed full of tools, read from text lines.

export type Tool = { id: string; name: string; copies: number };
export type Result<T> = { ok: true; value: T } | { ok: false; error: string };
export type LineError = { line: number; error: string };

/** The tool written as `id, name, copies`, or what is wrong with the line. */
export function parseTool(line: string): Result<Tool> {
  const fields = line.split(",").map((field) => field.trim());
  const [id = "", name = "", copies = ""] = fields;
  if (fields.length !== 3) {
    return { ok: false, error: `expected 3 fields, got ${fields.length}` };
  }
  if (id === "") {
    return { ok: false, error: "empty id" };
  }
  if (name === "") {
    return { ok: false, error: "empty name" };
  }
  if (!/^[0-9]+$/.test(copies)) {
    return { ok: false, error: `invalid copies: ${copies}` };
  }
  return { ok: true, value: { id, name, copies: Number(copies) } };
}

/** Items by id. */
export class Registry<T extends { id: string }> {
  readonly #items = new Map<string, T>();

  add(item: T): void {
    if (this.#items.has(item.id)) {
      throw new Error(`duplicate id: ${item.id}`);
    }
    this.#items.set(item.id, item);
  }

  get(id: string): T | undefined {
    return this.#items.get(id);
  }

  get size(): number {
    return this.#items.size;
  }

  all(): T[] {
    return [...this.#items.values()];
  }
}

/** Every valid line in a registry, and the problems of the others. */
export function loadShed(lines: Iterable<string>): {
  shed: Registry<Tool>;
  errors: LineError[];
} {
  const shed = new Registry<Tool>();
  const errors: LineError[] = [];
  let number = 0;
  for (const line of lines) {
    number++;
    if (line.trim() === "") {
      continue;
    }
    const parsed = parseTool(line);
    if (!parsed.ok) {
      errors.push({ line: number, error: parsed.error });
    } else if (shed.get(parsed.value.id)) {
      errors.push({ line: number, error: `duplicate id: ${parsed.value.id}` });
    } else {
      shed.add(parsed.value);
    }
  }
  return { shed, errors };
}
