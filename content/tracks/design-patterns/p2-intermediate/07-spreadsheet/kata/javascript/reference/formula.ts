import { Range } from "./range.ts";

export type Lookup = (name: string) => number;

/** A parsed formula: each kind of expression is its own class (Interpreter). */
export interface Expr {
  eval(cells: Lookup): number;
  refs(): Set<string>;
}

class Num implements Expr {
  readonly value: number;
  constructor(value: number) {
    this.value = value;
  }
  eval(): number {
    return this.value;
  }
  refs(): Set<string> {
    return new Set();
  }
}

class Ref implements Expr {
  readonly name: string;
  constructor(name: string) {
    this.name = name;
  }
  eval(cells: Lookup): number {
    return cells(this.name);
  }
  refs(): Set<string> {
    return new Set([this.name]);
  }
}

class Binary implements Expr {
  readonly op: string;
  readonly left: Expr;
  readonly right: Expr;
  constructor(op: string, left: Expr, right: Expr) {
    this.op = op;
    this.left = left;
    this.right = right;
  }
  eval(cells: Lookup): number {
    const a = this.left.eval(cells);
    const b = this.right.eval(cells);
    switch (this.op) {
      case "+":
        return a + b;
      case "-":
        return a - b;
      case "*":
        return a * b;
      default:
        return a / b;
    }
  }
  refs(): Set<string> {
    return new Set([...this.left.refs(), ...this.right.refs()]);
  }
}

class Sum implements Expr {
  readonly range: Range;
  constructor(range: Range) {
    this.range = range;
  }
  eval(cells: Lookup): number {
    let total = 0;
    for (const name of this.range) total += cells(name);
    return total;
  }
  refs(): Set<string> {
    return new Set(this.range);
  }
}

const REF = /^[A-Z][1-9][0-9]?$/;

class Parser {
  readonly text: string;
  pos = 0;
  constructor(text: string) {
    this.text = text;
  }

  error(): Error {
    return new Error(`cannot read the formula ${this.text} at position ${this.pos}`);
  }

  skip(): void {
    while (this.text[this.pos] === " ") this.pos++;
  }

  peek(): string {
    this.skip();
    return this.text[this.pos] ?? "";
  }

  expect(c: string): void {
    if (this.peek() !== c) throw this.error();
    this.pos++;
  }

  expr(): Expr {
    let left = this.term();
    while (this.peek() === "+" || this.peek() === "-") {
      const op = this.text[this.pos++] ?? "";
      left = new Binary(op, left, this.term());
    }
    return left;
  }

  term(): Expr {
    let left = this.factor();
    while (this.peek() === "*" || this.peek() === "/") {
      const op = this.text[this.pos++] ?? "";
      left = new Binary(op, left, this.factor());
    }
    return left;
  }

  factor(): Expr {
    const c = this.peek();
    if (c === "(") {
      this.pos++;
      const inner = this.expr();
      this.expect(")");
      return inner;
    }
    if (c >= "0" && c <= "9" && c !== "") {
      const match = /^[0-9]+(\.[0-9]+)?/.exec(this.text.slice(this.pos));
      const number = match?.[0] ?? "";
      this.pos += number.length;
      if (this.text[this.pos] === ".") throw this.error();
      return new Num(Number(number));
    }
    if (this.text.startsWith("SUM(", this.pos)) {
      this.pos += 4;
      const first = this.ref();
      this.expect(":");
      const last = this.ref();
      this.expect(")");
      return new Sum(Range.parse(`${first}:${last}`));
    }
    return new Ref(this.ref());
  }

  ref(): string {
    this.skip();
    const name = /^[A-Za-z0-9]*/.exec(this.text.slice(this.pos))?.[0] ?? "";
    if (!REF.test(name)) throw this.error();
    this.pos += name.length;
    return name;
  }
}

/** Turns formula text (without the leading '=') into an expression tree. */
export function parse(text: string): Expr {
  const parser = new Parser(text);
  const expr = parser.expr();
  parser.skip();
  if (parser.pos !== text.length) throw parser.error();
  return expr;
}

export { Num };
