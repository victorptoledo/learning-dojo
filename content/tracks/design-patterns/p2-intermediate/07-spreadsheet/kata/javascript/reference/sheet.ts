import { Cell } from "./cell.ts";
import { Num, parse } from "./formula.ts";
import { type Style, Styles } from "./style.ts";

const NAME = /^[A-Z][1-9][0-9]?$/;
const NUMBER = /^-?[0-9]+(\.[0-9]+)?$/;

const inputsOf = new WeakMap<Snapshot, { inputs: Map<string, string>; styles: Map<string, Style> }>();

/** An opaque memento: only the Sheet reads it. */
export class Snapshot {
  constructor(inputs: Map<string, string>, styles: Map<string, Style>) {
    inputsOf.set(this, { inputs: new Map(inputs), styles: new Map(styles) });
  }
}

/** The mediator between cells, and the originator of snapshots (Memento). */
export class Sheet {
  #cells = new Map<string, Cell>();
  readonly #styles = new Styles();
  #styled = new Map<string, Style>();

  /** Sets a cell to a number, a formula starting with '=', or "" to clear it. Returns the cells whose value changed, each after the cells it depends on. */
  set(name: string, input: string): string[] {
    checkName(name);
    const cell = parseCell(input);
    const previous = this.#cells.get(name);
    const oldValue = this.value(name);
    this.#put(name, cell);
    if (cell !== undefined && this.#reaches(name, name, new Set())) {
      this.#put(name, previous);
      throw new Error(`the formula of ${name} would refer to itself`);
    }
    const order = this.#affected(name);
    const before = new Map(order.map((each) => [each, each === name ? oldValue : this.value(each)]));
    for (const each of order) this.#recompute(each);
    return order.filter((each) => before.get(each) !== this.value(each));
  }

  value(name: string): number {
    return this.#cells.get(name)?.value ?? 0;
  }

  input(name: string): string {
    return this.#cells.get(name)?.input ?? "";
  }

  save(): Snapshot {
    const inputs = new Map([...this.#cells].map(([name, cell]) => [name, cell.input]));
    return new Snapshot(inputs, this.#styled);
  }

  restore(snapshot: Snapshot): void {
    const saved = inputsOf.get(snapshot);
    if (saved === undefined) throw new Error("not a snapshot of a sheet");
    this.#cells = new Map();
    for (const [name, input] of saved.inputs) {
      const cell = parseCell(input);
      if (cell !== undefined) this.#cells.set(name, cell);
    }
    this.#styled = new Map(saved.styles);
    const done = new Set<string>();
    for (const name of this.#cells.keys()) this.#evaluate(name, done);
  }

  style(name: string, bold: boolean, color: string): void {
    checkName(name);
    this.#styled.set(name, this.#styles.of(bold, color));
  }

  styleOf(name: string): Style {
    return this.#styled.get(name) ?? this.#styles.plain();
  }

  distinctStyles(): number {
    return this.#styles.count();
  }

  #put(name: string, cell: Cell | undefined): void {
    if (cell === undefined) this.#cells.delete(name);
    else this.#cells.set(name, cell);
  }

  #reaches(start: string, target: string, seen: Set<string>): boolean {
    const cell = this.#cells.get(start);
    if (cell === undefined) return false;
    for (const ref of cell.formula.refs()) {
      if (ref === target) return true;
      if (!seen.has(ref)) {
        seen.add(ref);
        if (this.#reaches(ref, target, seen)) return true;
      }
    }
    return false;
  }

  #affected(start: string): string[] {
    const dirty = new Set<string>();
    this.#collect(start, dirty);
    const order = new Set<string>();
    for (const name of dirty) this.#visit(name, dirty, order);
    return [...order];
  }

  #collect(name: string, dirty: Set<string>): void {
    if (dirty.has(name)) return;
    dirty.add(name);
    for (const [other, cell] of this.#cells) {
      if (cell.formula.refs().has(name)) this.#collect(other, dirty);
    }
  }

  #visit(name: string, dirty: Set<string>, order: Set<string>): void {
    if (order.has(name)) return;
    const cell = this.#cells.get(name);
    if (cell !== undefined) {
      for (const ref of cell.formula.refs()) if (dirty.has(ref)) this.#visit(ref, dirty, order);
    }
    order.add(name);
  }

  #recompute(name: string): void {
    const cell = this.#cells.get(name);
    if (cell !== undefined) cell.value = cell.formula.eval((ref) => this.value(ref));
  }

  #evaluate(name: string, done: Set<string>): void {
    if (done.has(name)) return;
    done.add(name);
    const cell = this.#cells.get(name);
    if (cell === undefined) return;
    for (const ref of cell.formula.refs()) this.#evaluate(ref, done);
    this.#recompute(name);
  }
}

function checkName(name: string): void {
  if (!NAME.test(name)) throw new Error(`not a cell name: ${name}`);
}

function parseCell(input: string): Cell | undefined {
  if (input === "") return undefined;
  if (input.startsWith("=")) return new Cell(input, parse(input.slice(1)));
  if (NUMBER.test(input)) return new Cell(input, new Num(Number(input)));
  throw new Error(`a cell holds a number or a formula starting with '=': ${input}`);
}
