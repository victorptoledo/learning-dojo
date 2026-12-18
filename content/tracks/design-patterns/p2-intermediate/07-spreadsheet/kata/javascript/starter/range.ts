/** A rectangle of cells such as A1:C2. */
export class Range implements Iterable<string> {
  static parse(text: string): Range {
    throw new Error(`todo: parse ${text}`);
  }

  /** todo: walk the names row by row, computing each one as it goes. */
  [Symbol.iterator](): Iterator<string> {
    throw new Error("todo");
  }
}
