import type { Expr } from "./formula.ts";

/** One cell: what was typed, its parsed formula and its value. It knows no other cell. */
export class Cell {
  readonly input: string;
  readonly formula: Expr;
  value = 0;

  constructor(input: string, formula: Expr) {
    this.input = input;
    this.formula = formula;
  }
}
