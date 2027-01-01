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
  throw new Error("todo write tokenize()");
}

/** The tree of a whole expression. */
export function parse(source: string): Node {
  throw new Error("todo write parse()");
}

/** The tree as nested parentheses: (+ 1 (* 2 x)), (neg x), (call max a b). */
export function toSexpr(node: Node): string {
  throw new Error("todo write toSexpr()");
}

/** The value of a tree, with variables from env and the functions of BUILTINS. */
export function evaluate(node: Node, env: Readonly<Record<string, number>> = {}): number {
  throw new Error("todo write evaluate()");
}
