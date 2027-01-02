/** A lexer, a recursive-descent parser and a tree-walking evaluator for arithmetic expressions. */

/** A piece of the source: what it is, its text, and the position of its first character. */
export interface Token {
  kind: "number" | "ident" | "op" | "eof";
  text: string;
  pos: number;
}

export type Operator = "+" | "-" | "*" | "/" | "%" | "^";

/** A node of the syntax tree. */
export type Node =
  | { kind: "num"; value: number }
  | { kind: "var"; name: string }
  | { kind: "neg"; operand: Node }
  | { kind: "binary"; op: Operator; left: Node; right: Node }
  | { kind: "call"; name: string; args: Node[] };

/** The source is not an expression; `pos` is where the problem was found. */
export class ParseError extends Error {
  readonly pos: number;

  constructor(message: string, pos: number) {
    super(`${message} at position ${pos}`);
    this.name = "ParseError";
    this.pos = pos;
  }
}

/** The expression is well formed, but it has no value. */
export class EvalError extends Error {
  override name = "EvalError";
}

export interface Builtin {
  minArgs: number;
  maxArgs: number;
  apply: (...args: number[]) => number;
}

/** The functions an expression can call. */
export const BUILTINS: ReadonlyMap<string, Builtin> = new Map([
  ["abs", { minArgs: 1, maxArgs: 1, apply: Math.abs }],
  ["sqrt", { minArgs: 1, maxArgs: 1, apply: Math.sqrt }],
  ["min", { minArgs: 1, maxArgs: Infinity, apply: Math.min }],
  ["max", { minArgs: 1, maxArgs: Infinity, apply: Math.max }],
]);

/** The tokens of the source, ending with an "eof" token. */
export function tokenize(source: string): Token[] {
  const tokens: Token[] = [];
  let pos = 0;
  while (pos < source.length) {
    TOKEN.lastIndex = pos;
    const match = TOKEN.exec(source);
    if (!match) throw new ParseError(`unexpected character '${source[pos]}'`, pos);
    for (const kind of ["number", "ident", "op"] as const) {
      const text = match.groups![kind];
      if (text !== undefined) tokens.push({ kind, text, pos });
    }
    pos += match[0].length;
  }
  tokens.push({ kind: "eof", text: "", pos });
  return tokens;
}

/** The tree of a whole expression. */
export function parse(source: string): Node {
  const parser = new Parser(tokenize(source));
  const node = parser.expr();
  if (parser.peek().kind !== "eof") throw parser.unexpected("the end of the expression");
  return node;
}

/** The tree as nested parentheses: (+ 1 (* 2 x)), (neg x), (call max a b). */
export function toSexpr(node: Node): string {
  switch (node.kind) {
    case "num":
      return String(node.value);
    case "var":
      return node.name;
    case "neg":
      return `(neg ${toSexpr(node.operand)})`;
    case "binary":
      return `(${node.op} ${toSexpr(node.left)} ${toSexpr(node.right)})`;
    case "call":
      return `(${["call", node.name, ...node.args.map(toSexpr)].join(" ")})`;
  }
}

/** The value of a tree, with variables from env and the functions of BUILTINS. */
export function evaluate(node: Node, env: Readonly<Record<string, number>> = {}): number {
  switch (node.kind) {
    case "num":
      return node.value;
    case "var":
      if (!Object.hasOwn(env, node.name)) throw new EvalError(`unknown variable ${node.name}`);
      return env[node.name]!;
    case "neg":
      return -evaluate(node.operand, env);
    case "binary":
      return operate(node.op, evaluate(node.left, env), evaluate(node.right, env));
    case "call":
      return call(node.name, node.args.map((arg) => evaluate(arg, env)));
  }
}

const TOKEN = /\s+|(?<number>[0-9]+(\.[0-9]+)?)|(?<ident>[A-Za-z_][A-Za-z0-9_]*)|(?<op>[-+*/%^(),])/y;

function operate(op: Operator, a: number, b: number): number {
  if ((b === 0 && (op === "/" || op === "%")) || (op === "^" && a === 0 && b < 0)) {
    throw new EvalError("division by zero");
  }
  switch (op) {
    case "+":
      return a + b;
    case "-":
      return a - b;
    case "*":
      return a * b;
    case "/":
      return a / b;
    case "%":
      return a % b;
    case "^":
      return a ** b;
  }
}

function call(name: string, args: number[]): number {
  const builtin = BUILTINS.get(name);
  if (!builtin) throw new EvalError(`unknown function ${name}`);
  if (args.length < builtin.minArgs || args.length > builtin.maxArgs) {
    throw new EvalError(`wrong number of arguments for ${name}`);
  }
  if (name === "sqrt" && args[0]! < 0) throw new EvalError("the square root of a negative number");
  return builtin.apply(...args);
}

class Parser {
  readonly #tokens: Token[];
  #next = 0;

  constructor(tokens: Token[]) {
    this.#tokens = tokens;
  }

  peek(): Token {
    return this.#tokens[this.#next]!;
  }

  /** Takes the next token if it is one of these operators, and returns it. */
  take<Text extends string>(...texts: Text[]): Text | undefined {
    const { kind, text } = this.peek();
    const found = kind === "op" ? texts.find((candidate) => candidate === text) : undefined;
    if (found) this.#next++;
    return found;
  }

  expect(text: string): void {
    if (!this.take(text)) throw this.unexpected(`'${text}'`);
  }

  unexpected(wanted: string): ParseError {
    const { kind, text, pos } = this.peek();
    return new ParseError(`expected ${wanted} but found ${kind === "eof" ? "the end" : `'${text}'`}`, pos);
  }

  expr(): Node {
    let node = this.term();
    for (let op = this.take("+", "-"); op; op = this.take("+", "-")) {
      node = { kind: "binary", op, left: node, right: this.term() };
    }
    return node;
  }

  term(): Node {
    let node = this.unary();
    for (let op = this.take("*", "/", "%"); op; op = this.take("*", "/", "%")) {
      node = { kind: "binary", op, left: node, right: this.unary() };
    }
    return node;
  }

  unary(): Node {
    return this.take("-") ? { kind: "neg", operand: this.unary() } : this.power();
  }

  power(): Node {
    const left = this.atom();
    const op = this.take("^");
    return op ? { kind: "binary", op, left, right: this.unary() } : left;
  }

  // take(...) moves on only if the next token is one of these operators
  atom(): Node {
    if (this.take("(")) {
      const node = this.expr();
      this.expect(")");
      return node;
    }
    const { kind, text } = this.peek();
    if (kind !== "number" && kind !== "ident") throw this.unexpected("a number, a name or '('");
    this.#next++;
    if (kind === "number") return { kind: "num", value: Number(text) };
    return this.take("(") ? { kind: "call", name: text, args: this.args() } : { kind: "var", name: text };
  }

  /** The arguments of a call, after its opening parenthesis. */
  args(): Node[] {
    if (this.take(")")) return [];
    const args = [this.expr()];
    while (this.take(",")) args.push(this.expr());
    this.expect(")");
    return args;
  }
}
