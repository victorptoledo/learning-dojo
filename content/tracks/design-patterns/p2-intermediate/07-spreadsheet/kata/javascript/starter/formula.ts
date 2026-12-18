export type Lookup = (name: string) => number;

/** A parsed formula. todo: one class per kind of expression (number, reference, operation, SUM). */
export interface Expr {
  eval(cells: Lookup): number;
  refs(): Set<string>;
}

/** todo: numbers, cell references, + - * /, parentheses and SUM(A1:B2), without the '='. */
export function parse(text: string): Expr {
  throw new Error(`todo: parse ${text}`);
}
