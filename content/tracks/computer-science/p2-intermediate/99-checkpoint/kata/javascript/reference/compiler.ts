import { CompileError, type BinaryOp, type Instr } from "./bytecode.ts";

/** Compiles a small imperative language to stack-machine bytecode. */
export function compile(source: string): Instr[] {
  const compiler = new Compiler(tokenize(source));
  compiler.statements();
  return compiler.code;
}

interface Token {
  kind: "number" | "name" | "symbol" | "newline" | "end"; // a keyword is a symbol too
  text: string;
  line: number;
}

const KEYWORDS = new Set(["let", "print", "while", "if", "else"]);
const SUMS = { "+": "ADD", "-": "SUB" } as const;
const PRODUCTS = { "*": "MUL", "/": "DIV", "%": "MOD" } as const;
const COMPARISONS = { "<": "LT", "<=": "LE", ">": "GT", ">=": "GE", "==": "EQ", "!=": "NE" } as const;
const TOKEN =
  /[ \t\r]+|#[^\n]*|(?<newline>\n)|(?<number>[0-9]+)|(?<name>[A-Za-z_][A-Za-z0-9_]*)|(?<symbol>[<>=!]=|[-+*/%<>=(){};])/y;

function tokenize(source: string): Token[] {
  const tokens: Token[] = [];
  let line = 1;
  let pos = 0;
  while (pos < source.length) {
    TOKEN.lastIndex = pos;
    const match = TOKEN.exec(source);
    if (!match) throw new CompileError(`unexpected character '${source[pos]}'`, line);
    const text = match[0];
    const { newline, number, name, symbol } = match.groups!;
    if (number && BigInt(number) >= 2n ** 63n) throw new CompileError(`number too large: ${number}`, line);
    if (number) tokens.push({ kind: "number", text, line });
    if (name) tokens.push({ kind: KEYWORDS.has(name) ? "symbol" : "name", text, line });
    if (symbol) tokens.push({ kind: "symbol", text, line });
    if (newline) tokens.push({ kind: "newline", text, line: line++ });
    pos += text.length;
  }
  return [...tokens, { kind: "end", text: "", line }];
}

/** A recursive-descent parser that emits code while it recognises each rule. */
class Compiler {
  readonly code: Instr[] = [];
  readonly #tokens: Token[];
  readonly #slots = new Map<string, number>();
  #next = 0;

  constructor(tokens: Token[]) {
    this.#tokens = tokens;
  }

  /** Statements up to the symbol `end`, or up to the end of the input. */
  statements(end?: string): void {
    this.#skipSeparators();
    while (!(end ? this.#at(end) : this.#peek().kind === "end")) {
      this.#statement();
      if (!(this.#isSeparator() || this.#at("}") || this.#peek().kind === "end")) {
        throw this.#unexpected("the end of the statement");
      }
      this.#skipSeparators();
    }
  }

  #peek(): Token {
    return this.#tokens[this.#next]!;
  }

  #at(text: string): boolean {
    return this.#peek().kind === "symbol" && this.#peek().text === text;
  }

  /** Takes the next token if it is one of these symbols or keywords. */
  #accept<Text extends string>(...texts: Text[]): Text | undefined {
    const found = texts.find((text) => this.#at(text));
    if (found) this.#next++;
    return found;
  }

  #expect(text: string): void {
    if (!this.#accept(text)) throw this.#unexpected(`'${text}'`);
  }

  #name(): Token {
    const token = this.#peek();
    if (token.kind !== "name") throw this.#unexpected("a variable name");
    this.#next++;
    return token;
  }

  #unexpected(wanted: string): CompileError {
    const { kind, text, line } = this.#peek();
    const found = kind === "end" ? "the end of the input" : kind === "newline" ? "the end of the line" : `'${text}'`;
    return new CompileError(`expected ${wanted} but found ${found}`, line);
  }

  #isSeparator(): boolean {
    return this.#peek().kind === "newline" || this.#at(";");
  }

  #skipSeparators(): void {
    while (this.#isSeparator()) this.#next++;
  }

  #slot({ text, line }: Token): number {
    const slot = this.#slots.get(text);
    if (slot === undefined) throw new CompileError(`undefined variable '${text}'`, line);
    return slot;
  }

  /** Emits a jump and returns a function that makes it land on the next instruction. */
  #jump(op: "JUMP" | "JUMP_IF_ZERO"): () => void {
    const jump = { op, target: 0 };
    this.code.push(jump);
    return () => {
      jump.target = this.code.length;
    };
  }

  #block(): void {
    this.#expect("{");
    this.statements("}");
    this.#expect("}");
  }

  #statement(): void {
    switch (this.#accept("let", "print", "while", "if")) {
      case "let":
        return this.#let();
      case "print":
        this.#expression();
        this.code.push({ op: "PRINT" });
        return;
      case "while":
        return this.#while();
      case "if":
        return this.#if();
    }
    if (this.#peek().kind !== "name") throw this.#unexpected("a statement");
    const name = this.#name();
    this.#expect("=");
    this.#expression();
    this.code.push({ op: "STORE", slot: this.#slot(name) });
  }

  // the methods run after the keyword was taken
  #let(): void {
    const name = this.#name();
    if (this.#slots.has(name.text)) throw new CompileError(`'${name.text}' is already declared`, name.line);
    this.#expect("=");
    this.#expression(); // before the declaration: `let x = x` is an error
    const slot = this.#slots.size;
    this.#slots.set(name.text, slot);
    this.code.push({ op: "STORE", slot });
  }

  #while(): void {
    const start = this.code.length;
    this.#expression();
    const landHere = this.#jump("JUMP_IF_ZERO"); // emits with target 0, returns a function that patches it
    this.#block();
    this.code.push({ op: "JUMP", target: start });
    landHere(); // target = this.code.length
  }

  #if(): void {
    this.#expression();
    const elseHere = this.#jump("JUMP_IF_ZERO");
    this.#block();
    if (!this.#accept("else")) return elseHere();
    const endHere = this.#jump("JUMP");
    elseHere();
    if (this.#accept("if")) this.#if();
    else this.#block();
    endHere();
  }

  #expression(): void {
    this.#sum();
    const comparison = this.#operator(COMPARISONS);
    if (!comparison) return;
    this.#sum();
    this.code.push({ op: comparison });
    const { line } = this.#peek();
    if (this.#operator(COMPARISONS)) throw new CompileError("comparisons cannot be chained", line);
  }

  #sum(): void {
    this.#leftAssociative(SUMS, () => this.#product());
  }

  #product(): void {
    this.#leftAssociative(PRODUCTS, () => this.#unary());
  }

  #leftAssociative(operators: Readonly<Record<string, BinaryOp>>, operand: () => void): void {
    operand();
    for (let op = this.#operator(operators); op; op = this.#operator(operators)) {
      operand();
      this.code.push({ op });
    }
  }

  #operator(operators: Readonly<Record<string, BinaryOp>>): BinaryOp | undefined {
    const symbol = this.#accept(...Object.keys(operators));
    return symbol ? operators[symbol] : undefined;
  }

  #unary(): void {
    if (!this.#accept("-")) return this.#atom();
    this.#unary();
    this.code.push({ op: "NEG" });
  }

  #atom(): void {
    if (this.#accept("(")) {
      this.#expression();
      this.#expect(")");
    } else if (this.#peek().kind === "number") {
      this.code.push({ op: "PUSH", value: BigInt(this.#peek().text) });
      this.#next++;
    } else if (this.#peek().kind === "name") {
      this.code.push({ op: "LOAD", slot: this.#slot(this.#name()) });
    } else {
      throw this.#unexpected("a number, a variable or '('");
    }
  }
}
