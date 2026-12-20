const SHAPE = /^([A-Z])([1-9][0-9]?):([A-Z])([1-9][0-9]?)$/;

/** A rectangle of cells such as A1:C2, walked row by row without building a list (Iterator). */
export class Range implements Iterable<string> {
  readonly #firstColumn: number;
  readonly #firstRow: number;
  readonly #lastColumn: number;
  readonly #lastRow: number;

  private constructor(firstColumn: number, firstRow: number, lastColumn: number, lastRow: number) {
    this.#firstColumn = firstColumn;
    this.#firstRow = firstRow;
    this.#lastColumn = lastColumn;
    this.#lastRow = lastRow;
  }

  static parse(text: string): Range {
    const match = SHAPE.exec(text);
    if (match === null) throw new Error(`not a range: ${text}`);
    const [, c1 = "", r1 = "", c2 = "", r2 = ""] = match;
    const range = new Range(c1.charCodeAt(0), Number(r1), c2.charCodeAt(0), Number(r2));
    if (range.#firstColumn > range.#lastColumn || range.#firstRow > range.#lastRow) {
      throw new Error(`a range goes from its top-left to its bottom-right cell: ${text}`);
    }
    return range;
  }

  *[Symbol.iterator](): Iterator<string> {
    for (let row = this.#firstRow; row <= this.#lastRow; row++) {
      for (let column = this.#firstColumn; column <= this.#lastColumn; column++) {
        yield `${String.fromCharCode(column)}${row}`;
      }
    }
  }
}
